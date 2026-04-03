import os
from google import genai
from google.genai import types

def generate_summary_and_tags(text):
    """
    Calls the Gemini Flash API model evaluating large extracted documents for summarizations and logical tagging.
    """
    api_key = os.environ.get('GEMINI_API_KEY')
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is missing")
        
    client = genai.Client(
        api_key=api_key,
        http_options={'timeout': 30_000},  # 30 second timeout
    )
    
    prompt = f"""
You are an intelligent educational assistant processing a newly uploaded reading resource.
Please read the provided text and strictly output ONLY a valid JSON object matching the schema.

Requirements:
1. `summary` must be a high-quality 5-sentence paragraph summarizing the full text.
2. `tags` must be a list of 5 to 10 relevant keywords.
3. `is_flagged` must be true IF the text contains EXAM LEAKS (e.g. answer keys, explicit test banks) OR OFFENSIVE CONTENT (hate speech, explicit material).
4. `moderation_reason` must be a short string describing why it was flagged, or empty if `is_flagged` is false.

Text to analyze:
{text}
"""
    
    # Mock offline response for automated tests
    if api_key == "AIzaSyA_mock_gemini_key_for_testing":
        is_mock_flagged = "explicit test bank" in text.lower() or "hate speech" in text.lower()
        reason = "Contains explicit test material" if is_mock_flagged else ""
        return (
            "This is a mock 5-sentence summary generated because you used a testing API key. "
            "It proves the Celery background task can successfully intercept and parse Gemini responses. "
            "The asynchronous job completes the model generation safely. "
            "Extracted content is summarized and packaged into JSON. "
            "Database fields are finally updated accurately with these results.",
            ["mocking", "testing", "ai-integration", "background-tasks", "celery"],
            is_mock_flagged,
            reason
        )

    response = client.models.generate_content(
        model='gemini-1.5-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema={
                "type": "object", 
                "properties": {
                    "summary": {"type": "string"}, 
                    "tags": {"type": "array", "items": {"type": "string"}},
                    "is_flagged": {"type": "boolean"},
                    "moderation_reason": {"type": "string"}
                }
            },
            temperature=0.4,
        ),
    )
    
    import json
    try:
        data = json.loads(response.text)
        return data.get('summary', ''), data.get('tags', []), data.get('is_flagged', False), data.get('moderation_reason', '')
    except Exception as e:
        raise Exception(f"Failed to parse Gemini response: {e}")

def generate_embedding(text):
    """
    Calls the Gemini Embedding API model to convert text summaries into a 768-dimensional float vector.
    """
    api_key = os.environ.get('GEMINI_API_KEY')
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is missing")
        
    client = genai.Client(
        api_key=api_key,
        http_options={'timeout': 30_000},
    )
    
    # Mock offline response for automated tests
    if api_key == "AIzaSyA_mock_gemini_key_for_testing":
        return [0.0123] * 768
        
    try:
        response = client.models.embed_content(
            model='text-embedding-004',
            contents=text,
        )
        return response.embeddings[0].values
    except Exception as e:
        raise Exception(f"Failed to generate Gemini embedding: {e}")

