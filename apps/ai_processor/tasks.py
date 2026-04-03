import logging
from celery import shared_task
from apps.resources.models import Resource
from .services import extract_text

logger = logging.getLogger(__name__)

@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=60,
    autoretry_for=(Exception,),
    retry_backoff=True,
    acks_late=True,
)
def process_resource_text(self, resource_id):
    """
    Background Task retrieving PDF/DOCX content inside of the AWS S3 buckets asynchronously, 
    populating Resource.extracted_text avoiding Web Thread bottlenecks.
    """
    try:
        resource = Resource.objects.get(id=resource_id)
        if resource.extraction_status == 'COMPLETED':
            return f"Resource {resource_id} text already extracted."
            
        resource.extraction_status = 'PROCESSING'
        resource.save(update_fields=['extraction_status'])
        
        with resource.file.open('rb') as f:
            text = extract_text(f, resource.file_type)
        
        resource.extracted_text = text
        
        # Phase 10: Trigger Gemini Processing on successful extraction
        if text:
            from .gemini_client import generate_summary_and_tags, generate_embedding
            
            # Truncate extremely large texts to guard against prompt injection and API limits
            safe_text = text[:50000] if len(text) > 50000 else text
            
            try:
                summary, tags, is_flagged, mod_reason = generate_summary_and_tags(safe_text)
                resource.summary = summary
                resource.tags = tags
                resource.is_flagged = is_flagged
                resource.moderation_reason = mod_reason
                
                if is_flagged:
                    resource.moderation_status = 'PENDING'
                    
                if summary:
                    try:
                        embedding = generate_embedding(summary)
                        resource.embedding = embedding
                    except Exception as embed_e:
                        logger.warning(f"Embedding generation failed for {resource_id}: {str(embed_e)}")
                
            except Exception as e:
                logger.error(f"Gemini processing failed for {resource_id}: {str(e)}")
                # Continue saving the extracted text even if Gemini fails early
        
        resource.extraction_status = 'COMPLETED'
        resource.save(update_fields=['extracted_text', 'extraction_status', 'summary', 'tags', 'is_flagged', 'moderation_status', 'moderation_reason', 'embedding'])
        return f"Successfully extracted text and generated AI metadata for Resource {resource_id}"
        
    except Resource.DoesNotExist:
        # Don't retry for missing records
        return f"Resource {resource_id} not found."
    except Exception as e:
        logger.error(f"Extraction failed for {resource_id}: {str(e)}")
        if 'resource' in locals() and hasattr(resource, 'id'):
            resource.extraction_status = 'FAILED'
            resource.save(update_fields=['extraction_status'])
        raise  # Let Celery's autoretry handle the retry
