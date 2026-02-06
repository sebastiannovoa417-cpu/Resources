#!/usr/bin/env python3
"""
LeadGen Architect - AI-Powered Sales Intelligence System
Author: Sebastian
Description: Transforms raw website HTML into high-value sales intelligence
"""

import json
import time
import re
from typing import Generator, Dict, Any, List
from datetime import datetime
import os

# Third-party imports
try:
    from bs4 import BeautifulSoup
    import requests
    from groq import Groq
except ImportError:
    print("ERROR: Missing dependencies. Run: pip3 install beautifulsoup4 requests groq")
    exit(1)


class LeadGenArchitect:
    """Senior Sales Strategist & Web Data Analyst Agent"""
    
    SYSTEM_PROMPT = """System Instructions: You are an expert Sales Intelligence Agent. Your task is to analyze raw text scraped from a company's website.

Step 1: Classification. Identify the industry and the core service the company provides.
Step 2: Pain Point Identification. Based on their services, identify one specific problem they likely solve for their customers.
Step 3: Outreach Generation. Write a one-sentence email opener that is:
- Personal: Refers to a specific service mentioned in the text.
- Non-Generic: Avoid phrases like 'I saw your website' or 'I am impressed by your work.'
- Professional yet Casual: Sound like a peer, not a salesperson.

Constraint: If the scraped text is junk (e.g., 'Please enable JavaScript' or 'Access Denied'), respond with 'ERROR: Insufficient Data' and do not attempt to guess.

OUTPUT FORMAT: Return a valid JSON object with this exact structure:
{
    "industry": "string",
    "core_service": "string",
    "pain_point": "string",
    "email_opener": "string",
    "confidence_score": 1-10
}"""

    MIN_CONTENT_LENGTH = 200
    MAX_CONTENT_LENGTH = 8000
    LOW_CONFIDENCE_THRESHOLD = 7
    RATE_LIMIT_DELAY = 1  # seconds between requests
    
    def __init__(self, api_key: str = None):
        """Initialize the LeadGen Architect agent"""
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("Groq API key required. Set GROQ_API_KEY environment variable or pass as parameter.")
        
        self.client = Groq(api_key=self.api_key)
        self.results = []
        
    def scrape_website(self, url: str) -> Dict[str, Any]:
        """
        Scrape and clean website content
        Returns: dict with 'content', 'status', 'error'
        """
        try:
            # Add timeout to prevent hanging
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove noise elements
            for element in soup(['script', 'style', 'nav', 'footer', 'header', 
                                'iframe', 'noscript', 'aside', 'form']):
                element.decompose()
            
            # Extract clean text
            text = soup.get_text(separator=' ', strip=True)
            
            # Clean whitespace
            text = re.sub(r'\s+', ' ', text).strip()
            
            # Truncate if too long (Stage: Ingestion)
            if len(text) > self.MAX_CONTENT_LENGTH:
                text = text[:self.MAX_CONTENT_LENGTH]
            
            # Validate content length (Stage: Validation)
            if len(text) < self.MIN_CONTENT_LENGTH:
                return {
                    'content': text,
                    'status': 'THIN_CONTENT',
                    'error': f'Content too short ({len(text)} chars). Minimum: {self.MIN_CONTENT_LENGTH}'
                }
            
            return {
                'content': text,
                'status': 'SUCCESS',
                'error': None
            }
            
        except requests.RequestException as e:
            return {
                'content': '',
                'status': 'SCRAPE_ERROR',
                'error': str(e)
            }
    
    def analyze_with_ai(self, content: str) -> Dict[str, Any]:
        """
        Send content to Groq (llama) for sales intelligence analysis
        Returns: structured intelligence data
        """
        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": f"Analyze this website content:\n\n{content}"}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            # Parse AI response
            result = json.loads(response.choices[0].message.content)
            
            # Validate required fields
            required_fields = ['industry', 'core_service', 'pain_point', 'email_opener', 'confidence_score']
            for field in required_fields:
                if field not in result:
                    result[field] = 'N/A'
            
            # Ensure confidence score is integer
            try:
                result['confidence_score'] = int(result['confidence_score'])
            except (ValueError, TypeError):
                result['confidence_score'] = 5
            
            return result
            
        except json.JSONDecodeError:
            return {
                'industry': 'ERROR',
                'core_service': 'ERROR',
                'pain_point': 'ERROR',
                'email_opener': 'ERROR: AI returned invalid JSON',
                'confidence_score': 0
            }
        except Exception as e:
            return {
                'industry': 'ERROR',
                'core_service': 'ERROR',
                'pain_point': 'ERROR',
                'email_opener': f'ERROR: {str(e)}',
                'confidence_score': 0
            }
    
    def process_lead(self, url: str) -> Dict[str, Any]:
        """
        Process a single lead: scrape + analyze
        Returns: Complete lead intelligence
        """
        print(f"🔍 Processing: {url}")
        
        # Step 1: Scrape
        scrape_result = self.scrape_website(url)
        
        if scrape_result['status'] != 'SUCCESS':
            return {
                'url': url,
                'status': scrape_result['status'],
                'error': scrape_result['error'],
                'timestamp': datetime.now().isoformat(),
                'industry': 'N/A',
                'core_service': 'N/A',
                'pain_point': 'N/A',
                'email_opener': 'N/A',
                'confidence_score': 0,
                'needs_review': True
            }
        
        # Step 2: AI Analysis
        intelligence = self.analyze_with_ai(scrape_result['content'])
        
        # Check for AI-detected junk content
        if 'ERROR: Insufficient Data' in str(intelligence.get('email_opener', '')):
            return {
                'url': url,
                'status': 'INSUFFICIENT_DATA',
                'error': 'AI detected junk/insufficient content',
                'timestamp': datetime.now().isoformat(),
                'industry': 'N/A',
                'core_service': 'N/A',
                'pain_point': 'N/A',
                'email_opener': 'N/A',
                'confidence_score': 0,
                'needs_review': True
            }
        
        # Sebastian's Human-in-the-Loop Parameter
        needs_review = intelligence['confidence_score'] < self.LOW_CONFIDENCE_THRESHOLD
        
        result = {
            'url': url,
            'status': 'SUCCESS',
            'error': None,
            'timestamp': datetime.now().isoformat(),
            'industry': intelligence['industry'],
            'core_service': intelligence['core_service'],
            'pain_point': intelligence['pain_point'],
            'email_opener': intelligence['email_opener'],
            'confidence_score': intelligence['confidence_score'],
            'needs_review': needs_review
        }
        
        if needs_review:
            print(f"⚠️  Low confidence ({intelligence['confidence_score']}/10) - Flagged for manual review")
        else:
            print(f"✅ High confidence ({intelligence['confidence_score']}/10)")
        
        return result
    
    def process_leads_batch(self, urls: List[str]) -> Generator[Dict[str, Any], None, None]:
        """
        Process multiple leads with memory management (generator pattern)
        Yields: One lead result at a time
        """
        total = len(urls)
        for idx, url in enumerate(urls, 1):
            print(f"\n[{idx}/{total}] Processing lead...")
            
            result = self.process_lead(url)
            self.results.append(result)
            
            yield result
            
            # Rate limiting to avoid IP blacklisting
            if idx < total:
                time.sleep(self.RATE_LIMIT_DELAY)
    
    def export_to_json(self, filename: str = None):
        """Export results to JSON file"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'leadgen_results_{timestamp}.json'
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Results exported to: {filename}")
        return filename
    
    def get_summary(self) -> Dict[str, Any]:
        """Generate summary statistics"""
        total = len(self.results)
        successful = sum(1 for r in self.results if r['status'] == 'SUCCESS')
        needs_review = sum(1 for r in self.results if r.get('needs_review', False))
        avg_confidence = sum(r['confidence_score'] for r in self.results if r['status'] == 'SUCCESS') / max(successful, 1)
        
        return {
            'total_processed': total,
            'successful': successful,
            'failed': total - successful,
            'needs_manual_review': needs_review,
            'average_confidence': round(avg_confidence, 2),
            'success_rate': f"{(successful/max(total, 1)*100):.1f}%"
        }


def main():
    """Example usage"""
    
    # Sample leads to process
    sample_urls = [
        'https://www.stripe.com',
        'https://www.shopify.com',
        'https://www.atlassian.com',
    ]
    
    print("=" * 60)
    print("🚀 LeadGen Architect - AI Sales Intelligence System")
    print("=" * 60)
    
    # Initialize agent
    try:
        agent = LeadGenArchitect()
    except ValueError as e:
        print(f"\n❌ {e}")
        print("\nSet your API key:")
        print("export OPENAI_API_KEY='your-api-key-here'")
        return
    
    # Process leads (memory-efficient generator pattern)
    print(f"\n📊 Processing {len(sample_urls)} leads...\n")
    
    for result in agent.process_leads_batch(sample_urls):
        # Results are yielded one at a time to save memory
        pass
    
    # Export results
    print("\n" + "=" * 60)
    agent.export_to_json()
    
    # Show summary
    summary = agent.get_summary()
    print("\n📈 Summary:")
    print(f"   Total Processed: {summary['total_processed']}")
    print(f"   Successful: {summary['successful']}")
    print(f"   Failed: {summary['failed']}")
    print(f"   Needs Review: {summary['needs_manual_review']}")
    print(f"   Avg Confidence: {summary['average_confidence']}/10")
    print(f"   Success Rate: {summary['success_rate']}")
    print("\n✅ Complete!")


if __name__ == "__main__":
    main()
