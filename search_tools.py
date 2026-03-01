"""
Multi-source search tools for Arduino projects
Searches YouTube, GitHub, and Web for tutorials and resources
"""

import requests
import urllib.parse
from typing import List, Dict


class SearchTools:
    """Multi-source search tools for YouTube, GitHub, and Web"""
    
    YOUTUBE_LIMIT = 5
    GITHUB_LIMIT = 5
    WEB_LIMIT = 5
    
    @staticmethod
    def youtube_search(query: str) -> List[Dict]:
        """Search YouTube for Arduino tutorials"""
        try:
            # Use YouTube search URL
            search_query = urllib.parse.quote(f"{query} arduino tutorial")
            search_url = f"https://www.youtube.com/results?search_query={search_query}"
            
            # Return curated Arduino channels
            return [
                {
                    'title': f'{query} - Arduino Tutorial',
                    'url': search_url,
                    'channel': 'YouTube Search',
                    'duration': 'Various',
                    'description': f'Search YouTube for {query} Arduino tutorials'
                },
                {
                    'title': f'{query} - Paul McWhorter Arduino',
                    'url': f'https://www.youtube.com/results?search_query={urllib.parse.quote(query + " arduino paul mcwhorter")}',
                    'channel': 'Paul McWhorter',
                    'duration': 'Tutorial Series',
                    'description': 'Comprehensive Arduino tutorials'
                },
                {
                    'title': f'{query} - GreatScott Arduino',
                    'url': f'https://www.youtube.com/results?search_query={urllib.parse.quote(query + " arduino greatscott")}',
                    'channel': 'GreatScott!',
                    'duration': 'Project Videos',
                    'description': 'Arduino projects and explanations'
                }
            ][:SearchTools.YOUTUBE_LIMIT]
        except Exception as e:
            print(f"YouTube search error: {e}")
            return []
    
    @staticmethod
    def github_search(query: str) -> List[Dict]:
        """Search GitHub for Arduino repositories"""
        try:
            headers = {
                'Accept': 'application/vnd.github.v3+json',
                'User-Agent': 'Arduino-Research-Bot'
            }
            
            # Extract key terms from query (first 3-5 important words)
            # Remove common words and keep technical terms
            words = query.lower().split()
            stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'with', 'using', 'for', 'system', 'project'}
            key_terms = [w for w in words if w not in stop_words and len(w) > 3][:5]
            
            # Build search query with key terms
            search_terms = ' '.join(key_terms) if key_terms else query.split()[0]
            
            # Try multiple search strategies
            search_queries = [
                f"{search_terms} arduino",
                f"{search_terms} esp32",
                f"arduino {key_terms[0]}" if key_terms else "arduino project"
            ]
            
            all_results = []
            
            for search_query in search_queries:
                encoded_query = urllib.parse.quote(search_query)
                url = f"https://api.github.com/search/repositories?q={encoded_query}&sort=stars&order=desc&per_page=3"
                
                print(f"🔍 GitHub API: {search_query}")
                response = requests.get(url, headers=headers, timeout=10)
                print(f"📊 GitHub Status: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    total = data.get('total_count', 0)
                    print(f"✅ Found {total} repositories for '{search_query}'")
                    
                    for repo in data.get('items', []):
                        # Avoid duplicates
                        repo_url = repo.get('html_url', '')
                        if not any(r['url'] == repo_url for r in all_results):
                            all_results.append({
                                'name': repo.get('name', ''),
                                'url': repo_url,
                                'description': repo.get('description', 'No description')[:150],
                                'stars': repo.get('stargazers_count', 0),
                                'language': repo.get('language', 'Arduino')
                            })
                    
                    # If we have enough results, stop searching
                    if len(all_results) >= SearchTools.GITHUB_LIMIT:
                        break
                elif response.status_code == 403:
                    print("⚠️ Rate limit exceeded")
                    break
            
            # Return results if found
            if all_results:
                print(f"✅ Returning {len(all_results)} GitHub repositories")
                return all_results[:SearchTools.GITHUB_LIMIT]
            
            # Fallback: Return curated Arduino repositories
            print("⚠️ No results found, using curated repositories")
            return [
                {
                    'name': 'Arduino Examples',
                    'url': 'https://github.com/arduino/arduino-examples',
                    'description': 'Official Arduino example sketches',
                    'stars': '1000+',
                    'language': 'Arduino'
                },
                {
                    'name': 'ESP32 Arduino',
                    'url': 'https://github.com/espressif/arduino-esp32',
                    'description': 'Arduino core for ESP32',
                    'stars': '10000+',
                    'language': 'C++'
                },
                {
                    'name': f'Search: {search_terms}',
                    'url': f'https://github.com/search?q={urllib.parse.quote(search_terms)}&type=repositories&s=stars&o=desc',
                    'description': f'Click to search GitHub for {search_terms} projects',
                    'stars': 'Various',
                    'language': 'Arduino'
                }
            ]
        except Exception as e:
            print(f"❌ GitHub search error: {e}")
            import traceback
            traceback.print_exc()
            
            # Return curated fallback
            return [
                {
                    'name': 'Arduino Projects',
                    'url': 'https://github.com/topics/arduino',
                    'description': 'Browse Arduino projects on GitHub',
                    'stars': 'Various',
                    'language': 'Arduino'
                },
                {
                    'name': 'ESP32 Projects',
                    'url': 'https://github.com/topics/esp32',
                    'description': 'Browse ESP32 projects on GitHub',
                    'stars': 'Various',
                    'language': 'C++'
                }
            ]
    
    @staticmethod
    def web_search(query: str) -> List[Dict]:
        """Search web for Arduino articles and documentation"""
        try:
            search_query = urllib.parse.quote(f"{query} arduino")
            
            # Curated Arduino resources
            results = [
                {
                    'title': f'{query} - Arduino Official Documentation',
                    'url': f'https://www.arduino.cc/search?q={search_query}',
                    'snippet': 'Official Arduino documentation and reference'
                },
                {
                    'title': f'{query} - Random Nerd Tutorials',
                    'url': f'https://randomnerdtutorials.com/?s={search_query}',
                    'snippet': 'Complete Arduino and ESP32 tutorials'
                },
                {
                    'title': f'{query} - Instructables',
                    'url': f'https://www.instructables.com/search/?q={search_query}',
                    'snippet': 'Step-by-step Arduino project guides'
                },
                {
                    'title': f'{query} - Arduino Project Hub',
                    'url': f'https://create.arduino.cc/projecthub/search?q={search_query}',
                    'snippet': 'Official Arduino projects and tutorials'
                },
                {
                    'title': f'{query} - Hackster.io',
                    'url': f'https://www.hackster.io/search?q={search_query}',
                    'snippet': 'Arduino projects from the community'
                }
            ]
            
            return results[:SearchTools.WEB_LIMIT]
        except Exception as e:
            print(f"Web search error: {e}")
            return []
    
    @staticmethod
    def search_all_sources(query: str) -> Dict:
        """Search across all sources"""
        print(f"🔍 Searching for: {query}")
        
        print("📺 Searching YouTube...")
        youtube_results = SearchTools.youtube_search(query)
        
        print("💻 Searching GitHub...")
        github_results = SearchTools.github_search(query)
        
        print("🌐 Searching Web...")
        web_results = SearchTools.web_search(query)
        
        return {
            'youtube': youtube_results,
            'github': github_results,
            'web': web_results
        }
