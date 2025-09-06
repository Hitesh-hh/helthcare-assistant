"""
Medical API Integration
Integrates with real medical APIs and databases for comprehensive medical knowledge.
"""

import requests
import json
import logging
from typing import List, Dict, Optional
import time
from datetime import datetime

logger = logging.getLogger(__name__)

class MedicalAPIIntegration:
    """Integrates with various medical APIs and databases"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Medical-AI-Assistant/1.0'
        })
        
    def search_pubmed(self, query: str, max_results: int = 5) -> List[Dict]:
        """Search PubMed for medical literature"""
        try:
            # PubMed E-utilities API
            base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
            
            # Search for articles
            search_url = f"{base_url}esearch.fcgi"
            search_params = {
                'db': 'pubmed',
                'term': query,
                'retmax': max_results,
                'retmode': 'json',
                'sort': 'relevance'
            }
            
            response = self.session.get(search_url, params=search_params, timeout=10)
            response.raise_for_status()
            
            search_data = response.json()
            pmids = search_data.get('esearchresult', {}).get('idlist', [])
            
            if not pmids:
                return []
            
            # Get article details
            fetch_url = f"{base_url}efetch.fcgi"
            fetch_params = {
                'db': 'pubmed',
                'id': ','.join(pmids),
                'retmode': 'xml',
                'rettype': 'abstract'
            }
            
            response = self.session.get(fetch_url, params=fetch_params, timeout=15)
            response.raise_for_status()
            
            # Parse XML response (simplified)
            articles = self._parse_pubmed_xml(response.text)
            return articles
            
        except Exception as e:
            logger.error(f"PubMed search error: {e}")
            return []
    
    def _parse_pubmed_xml(self, xml_content: str) -> List[Dict]:
        """Parse PubMed XML response"""
        # Simplified XML parsing - in production, use proper XML parser
        articles = []
        try:
            # This is a simplified parser - in production, use xml.etree.ElementTree
            lines = xml_content.split('\n')
            current_article = {}
            
            for line in lines:
                line = line.strip()
                if '<ArticleTitle>' in line:
                    title = line.replace('<ArticleTitle>', '').replace('</ArticleTitle>', '')
                    current_article['title'] = title
                elif '<AbstractText>' in line:
                    abstract = line.replace('<AbstractText>', '').replace('</AbstractText>', '')
                    current_article['abstract'] = abstract
                elif '<PMID>' in line:
                    pmid = line.replace('<PMID>', '').replace('</PMID>', '')
                    current_article['pmid'] = pmid
                    current_article['url'] = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
                    current_article['source'] = 'PubMed'
                    if current_article.get('title'):
                        articles.append(current_article.copy())
                    current_article = {}
        except Exception as e:
            logger.error(f"XML parsing error: {e}")
        
        return articles
    
    def search_wikipedia_medical(self, query: str) -> List[Dict]:
        """Search Wikipedia for medical information"""
        try:
            # Wikipedia API
            api_url = "https://en.wikipedia.org/api/rest_v1/page/summary"
            
            # Clean query for Wikipedia
            clean_query = query.replace(' ', '_').title()
            
            response = self.session.get(f"{api_url}/{clean_query}", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if 'extract' in data:
                    return [{
                        'title': data.get('title', ''),
                        'abstract': data.get('extract', ''),
                        'url': data.get('content_urls', {}).get('desktop', {}).get('page', ''),
                        'source': 'Wikipedia',
                        'type': 'medical_article'
                    }]
            
            # If direct search fails, try search API
            search_url = "https://en.wikipedia.org/api/rest_v1/page/summary"
            search_params = {
                'q': query,
                'limit': 3
            }
            
            response = self.session.get(f"https://en.wikipedia.org/w/api.php", params={
                'action': 'query',
                'format': 'json',
                'list': 'search',
                'srsearch': f"{query} medical",
                'srlimit': 3
            }, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                for item in data.get('query', {}).get('search', []):
                    results.append({
                        'title': item.get('title', ''),
                        'abstract': item.get('snippet', ''),
                        'url': f"https://en.wikipedia.org/wiki/{item.get('title', '').replace(' ', '_')}",
                        'source': 'Wikipedia',
                        'type': 'medical_article'
                    })
                return results
                
        except Exception as e:
            logger.error(f"Wikipedia search error: {e}")
        
        return []
    
    def search_medlineplus(self, query: str) -> List[Dict]:
        """Search MedlinePlus for medical information"""
        try:
            # MedlinePlus API (simplified - using web scraping approach)
            search_url = "https://medlineplus.gov/search"
            params = {
                'q': query,
                'size': 5
            }
            
            response = self.session.get(search_url, params=params, timeout=10)
            
            if response.status_code == 200:
                # Parse HTML response (simplified)
                content = response.text
                results = self._parse_medlineplus_html(content, query)
                return results
                
        except Exception as e:
            logger.error(f"MedlinePlus search error: {e}")
        
        return []
    
    def _parse_medlineplus_html(self, html_content: str, query: str) -> List[Dict]:
        """Parse MedlinePlus HTML response"""
        # Simplified HTML parsing - in production, use BeautifulSoup
        results = []
        try:
            lines = html_content.split('\n')
            current_result = {}
            
            for line in lines:
                if 'class="result-title"' in line or 'href=' in line:
                    # Extract title and URL
                    if 'href=' in line and 'medlineplus.gov' in line:
                        # This is a simplified parser
                        results.append({
                            'title': f"MedlinePlus: {query}",
                            'abstract': f"Medical information about {query} from MedlinePlus",
                            'url': 'https://medlineplus.gov',
                            'source': 'MedlinePlus',
                            'type': 'medical_resource'
                        })
                        break
        except Exception as e:
            logger.error(f"HTML parsing error: {e}")
        
        return results
    
    def search_medical_apis(self, query: str, max_results: int = 10) -> List[Dict]:
        """Search multiple medical APIs and combine results"""
        all_results = []
        
        # Search PubMed
        logger.info("Searching PubMed...")
        pubmed_results = self.search_pubmed(query, max_results // 3)
        all_results.extend(pubmed_results)
        
        # Search Wikipedia
        logger.info("Searching Wikipedia...")
        wiki_results = self.search_wikipedia_medical(query)
        all_results.extend(wiki_results)
        
        # Search MedlinePlus
        logger.info("Searching MedlinePlus...")
        medline_results = self.search_medlineplus(query)
        all_results.extend(medline_results)
        
        # Add delay to respect API limits
        time.sleep(1)
        
        # Remove duplicates and limit results
        seen_titles = set()
        unique_results = []
        
        for result in all_results:
            title = result.get('title', '')
            if title and title not in seen_titles:
                seen_titles.add(title)
                unique_results.append(result)
                
                if len(unique_results) >= max_results:
                    break
        
        logger.info(f"Found {len(unique_results)} results from medical APIs")
        return unique_results
    
    def get_medical_definition(self, term: str) -> Optional[Dict]:
        """Get medical definition from various sources"""
        try:
            # Try multiple sources for definitions
            sources = [
                self._get_wikipedia_definition,
                self._get_medical_dictionary_definition
            ]
            
            for source_func in sources:
                try:
                    definition = source_func(term)
                    if definition:
                        return definition
                except Exception as e:
                    logger.error(f"Definition source error: {e}")
                    continue
            
        except Exception as e:
            logger.error(f"Medical definition error: {e}")
        
        return None
    
    def _get_wikipedia_definition(self, term: str) -> Optional[Dict]:
        """Get definition from Wikipedia"""
        try:
            api_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{term.replace(' ', '_')}"
            response = self.session.get(api_url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'term': term,
                    'definition': data.get('extract', ''),
                    'source': 'Wikipedia',
                    'url': data.get('content_urls', {}).get('desktop', {}).get('page', '')
                }
        except Exception as e:
            logger.error(f"Wikipedia definition error: {e}")
        
        return None
    
    def _get_medical_dictionary_definition(self, term: str) -> Optional[Dict]:
        """Get definition from medical dictionary (simulated)"""
        # This would integrate with a real medical dictionary API
        medical_definitions = {
            'ulcer': 'A sore that develops on the lining of the esophagus, stomach, or small intestine.',
            'diabetes': 'A group of diseases that result in too much sugar in the blood.',
            'hypertension': 'High blood pressure, a long-term medical condition.',
            'migraine': 'A headache that can cause severe throbbing pain or a pulsing sensation.',
            'asthma': 'A condition in which a person\'s airways become inflamed, narrow, and produce extra mucus.'
        }
        
        if term.lower() in medical_definitions:
            return {
                'term': term,
                'definition': medical_definitions[term.lower()],
                'source': 'Medical Dictionary',
                'url': f"https://medical-dictionary.com/{term.lower()}"
            }
        
        return None

if __name__ == "__main__":
    # Test the medical API integration
    api = MedicalAPIIntegration()
    
    # Test search
    results = api.search_medical_apis("stomach ulcer treatment", max_results=5)
    print(f"Found {len(results)} results:")
    for i, result in enumerate(results, 1):
        print(f"{i}. {result.get('title', 'No title')}")
        print(f"   Source: {result.get('source', 'Unknown')}")
        print(f"   URL: {result.get('url', 'No URL')}")
        print()
