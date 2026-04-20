import argparse
import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from wordpress_xmlrpc import Client, WordPressPost
from wordpress_xmlrpc.methods.posts import NewPost

# Load environment variables
load_dotenv()

# Configuration from .env file
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
WP_URL = os.getenv("WP_URL")
WP_USERNAME = os.getenv("WP_USERNAME")
WP_PASSWORD = os.getenv("WP_PASSWORD")

# Initialize OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)

def rewrite_article(source_text, user_category=None):
    """
    Rewrites a source article into an SEO-optimized article and assigns a category.
    """
    system_prompt = """You are an expert blog writer who creates SEO-optimized, engaging,
    viral articles. Write in a friendly, conversational tone. Never use fluff.
    Every sentence must add value. Write for a general audience aged 25-45.
    Your task is to thoroughly rewrite the provided source article to make it unique and better."""

    category_instruction = f"Assign a category that matches the source category. If none is obvious, use '{user_category}'." if user_category else "Assign a single category that matches the source category."

    user_prompt = f"""Rewrite the following source article into a complete, publish-ready blog post with the following specs:

    ARTICLE TYPE   : Rewritten/Enhanced Article
    TONE           : professional yet friendly
    AUDIENCE       : General Audience

    REQUIRED STRUCTURE:
    1. SEO Title (max 60 characters, catchy)
    2. Meta Description (max 160 characters, add curiosity hook)
    3. URL Slug (short, keyword-rich, hyphens only)
    4. Article Body (HTML Format):
       - Engaging hook intro
       - Clear H2 headings
       - Well-structured paragraphs and H3 sub-sections where needed
       - "Key Takeaways" box at end
       - Conclusion with CTA
    5. Focus Keywords: List 5 relevant keywords used in the article
    6. Suggested Tags: List 5 relevant tags
    7. Category: {category_instruction}

    OUTPUT FORMAT: Return as a valid JSON object with the following exact keys:
    seo_title, meta_description, slug, body_html, focus_keywords, tags, category
    
    SOURCE ARTICLE:
    {source_text}
    """

    print(f"[*] Rewriting article...")
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={ "type": "json_object" },
            temperature=0.7
        )

        article_data = json.loads(response.choices[0].message.content)
        return article_data
        
    except Exception as e:
        print(f"[!] Error rewriting article: {e}")
        return None

def publish_to_wordpress(article_data):
    """
    Publishes the generated article to a WordPress site via XML-RPC.
    """
    print("[*] Connecting to WordPress...")
    
    if not all([WP_URL, WP_USERNAME, WP_PASSWORD]):
        print("[!] Error: WordPress credentials are not properly set in the .env file.")
        return

    try:
        wp = Client(WP_URL, WP_USERNAME, WP_PASSWORD)
        slug = article_data.get('slug', 'article')
        
        post = WordPressPost()
        post.title = article_data.get('seo_title', 'Untitled')
        
        content = article_data.get('body_html', '')
        post.content = content
        post.slug = slug
        
        # Tags and Category
        category = article_data.get('category', 'Uncategorized')
        tags = article_data.get('tags', [])
        
        if isinstance(category, str):
            category = [category]
            
        post.terms_names = {
            'post_tag': tags,
            'category': category
        }
        
        # Setting Meta Description for SEO (Works for RankMath, change to _yoast_wpseo_metadesc for Yoast)
        post.custom_fields = []
        post.custom_fields.append({
            'key': 'rank_math_description',
            'value': article_data.get('meta_description', '')
        })

        post.post_status = 'draft' 
        
        print("[*] Publishing the article...")
        post_id = wp.call(NewPost(post))
        print(f"[+] Successfully published as draft! Post ID: {post_id}")
        return post_id
        
    except Exception as e:
        print(f"[!] Error publishing to WordPress: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Rewrite and publish an SEO optimized article from a source.")
    parser.add_argument("--source_file", type=str, required=True, help="Path to the text file containing the source article.")
    parser.add_argument("--category", type=str, required=False, help="Optional fallback or suggested category.")
    
    args = parser.parse_args()
    
    try:
        with open(args.source_file, 'r', encoding='utf-8') as f:
            source_content = f.read()
    except Exception as e:
        print(f"[!] Error reading source file: {e}")
        exit(1)
        
    # 1. Generate text article
    article = rewrite_article(source_content, args.category)
    
    if article:
        print(f"\n[+] Generated SEO Title: {article.get('seo_title')}")
        print(f"[+] Assigned Category: {article.get('category')}")
        print(f"[+] Focus Keywords: {', '.join(article.get('focus_keywords', []))}\n")
        
        # 2. Publish to WordPress
        publish_to_wordpress(article)
