# SEOWriter - Article Rewriting & Publishing Guide

## Overview
This script is designed to take one or more source articles (provided as URLs or local text files), scrape their text and images, and completely rewrite them into a highly engaging, SEO-optimized blog post using the OpenAI API. The script will automatically publish the generated content as a draft to your WordPress website.

In accordance with specific project requirements, **this script does NOT use AI to generate images**, but instead perfectly preserves and embeds the original images from the source(s).

## Features
- **Multiple Source Support**: Combines information from multiple URLs or files into a single, cohesive article, or rewrites a single source to be 100% related while keeping plagiarism under 7%.
- **Automatic Scraping & Image Extraction**: Automatically fetches article content and extracts embedded image placeholders directly from web URLs.
- **Image Preservation**: Integrates all source images intelligently at the most accurate and contextually relevant places within the rewritten article.
- **Automated Categorization**: Instructs the AI model to determine and set the category based on the source article content dynamically.
- **SEO-Optimized**: Automatically formats the article with proper H2/H3 tags, bolded structures, "Key Takeaways" sections, Meta descriptions, and keyword-rich URL slugs.
- **Automated WordPress Publishing**: Connects directly to your server and uploads the newly generated article and its metadata as a Draft to your WordPress site over XML-RPC.

## Requirements & Setup

### 1. Install Dependencies
Ensure you have the necessary dependencies installed on your system. You can install them by running:
```bash
pip.exe install -r requirements.txt
```

### 2. Environment Variables (`.env`)
You need to create a `.env` file in the root workspace directory with the appropriate variables:
```dotenv
OPENAI_API_KEY=your_openai_api_key_here
WP_URL=https://yourwebsite.com/xmlrpc.php
WP_USERNAME=your_wp_username
WP_PASSWORD=your_wp_application_password
```
*(Note: It is considered a best practice to use a WordPress Application Password instead of your standard admin password to significantly improve security.)*

## How to Execute the Script

### Command Line Arguments
- `--sources` **(Required)**: One or more URLs or paths to text files containing the source articles.
- `--category` *(Optional)*: A fallback or suggested category. If omitted, the AI is prompted to dynamically determine the most accurate matching category from the text itself.

### Steps to Run

1. **Prepare your Sources:**
   You can provide live web URLs or local text files containing the original source articles.

2. **Run the Script:**
   Execute the `generate_article.py` script via the command line, providing one or more sources separated by a space:
   
   **Single URL Example:**
   ```bash
   python generate_article.py --sources https://example.com/article
   ```
   
   **Multiple URLs Example:**
   ```bash
   python generate_article.py --sources https://example.com/article1 https://example.com/article2
   ```
   
   **Example with a fallback category included:**
   ```bash
   python generate_article.py --sources https://example.com/article1 --category "Technology"
   ```

3. **What Happens Next?**
   - The script scrapes the text and captures image placeholders from the provided URLs (or reads the files).
   - If multiple sources are provided, the content is automatically aggregated.
   - It forwards the source material text to OpenAI's GPT-4o with strict guidelines to thoroughly rewrite it (plagiarism < 7%), improve the technical formatting structure, and embed the original HTML image tags back into the content accurately.
   - The AI identifies and matches the article's natural category.
   - The complete formatted article payload (receiving Title, Slugs, Formatting, SEO details, Images) is parsed as a JSON response and then successfully handed over to the WordPress handling function.
   - It authenticates into your active WP integration and publishes a newly structured **draft** formatted properly.

## Maintenance and Further Edits
Whenever there are newly requested changes, functional logic, or configuration variables appended to the base writing script `generate_article.py`, ensure that this `guide.md` documentation file is subsequently amended to consistently represent current script functionalities.
