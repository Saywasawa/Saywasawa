#!/usr/bin/env python3
"""
Backend API Testing for Mustard Seed Faith Song Generator
Tests all API endpoints for functionality and data persistence
"""

import requests
import json
import time
from datetime import datetime
import sys

# Backend URL from frontend .env
BACKEND_URL = "https://faith-moves-trees.preview.emergentagent.com/api"

class BackendTester:
    def __init__(self):
        self.base_url = BACKEND_URL
        self.test_results = []
        self.generated_songs = []
        
    def log_result(self, test_name, success, message, details=None):
        """Log test result"""
        result = {
            "test": test_name,
            "success": success,
            "message": message,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_name} - {message}")
        if details:
            print(f"   Details: {details}")
    
    def test_generate_song(self):
        """Test POST /api/generate-song endpoint"""
        print("\n=== Testing Song Generation API ===")
        
        try:
            # Test data as specified in requirements
            payload = {
                "theme": "Having A Mustard Seed-size Faith",
                "style": "Contemporary Worship"
            }
            
            print(f"Making request to: {self.base_url}/generate-song")
            print(f"Payload: {json.dumps(payload, indent=2)}")
            
            # Make request with timeout for AI processing
            response = requests.post(
                f"{self.base_url}/generate-song",
                json=payload,
                timeout=30  # AI generation can take time
            )
            
            print(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                song_data = response.json()
                print(f"Response data keys: {list(song_data.keys())}")
                
                # Validate required fields
                required_fields = ["id", "title", "lyrics", "theme", "style", "verse_reference", "created_at"]
                missing_fields = [field for field in required_fields if field not in song_data]
                
                if missing_fields:
                    self.log_result(
                        "Generate Song - Field Validation",
                        False,
                        f"Missing required fields: {missing_fields}",
                        song_data
                    )
                    return False
                
                # Validate lyrics structure
                lyrics = song_data.get("lyrics", "")
                required_sections = ["TITLE", "VERSE 1", "CHORUS", "VERSE 2", "BRIDGE"]
                missing_sections = [section for section in required_sections if section not in lyrics]
                
                if missing_sections:
                    self.log_result(
                        "Generate Song - Lyrics Structure",
                        False,
                        f"Missing lyrics sections: {missing_sections}",
                        {"lyrics_preview": lyrics[:200] + "..."}
                    )
                else:
                    self.log_result(
                        "Generate Song - Lyrics Structure",
                        True,
                        "All required lyrics sections present"
                    )
                
                # Validate theme and style match request
                if song_data["theme"] != payload["theme"]:
                    self.log_result(
                        "Generate Song - Theme Validation",
                        False,
                        f"Theme mismatch: expected '{payload['theme']}', got '{song_data['theme']}'"
                    )
                else:
                    self.log_result(
                        "Generate Song - Theme Validation",
                        True,
                        "Theme matches request"
                    )
                
                if song_data["style"] != payload["style"]:
                    self.log_result(
                        "Generate Song - Style Validation",
                        False,
                        f"Style mismatch: expected '{payload['style']}', got '{song_data['style']}'"
                    )
                else:
                    self.log_result(
                        "Generate Song - Style Validation",
                        True,
                        "Style matches request"
                    )
                
                # Validate verse reference
                if song_data["verse_reference"] != "Luke 17:5-6":
                    self.log_result(
                        "Generate Song - Verse Reference",
                        False,
                        f"Incorrect verse reference: {song_data['verse_reference']}"
                    )
                else:
                    self.log_result(
                        "Generate Song - Verse Reference",
                        True,
                        "Correct verse reference"
                    )
                
                # Store for later tests
                self.generated_songs.append(song_data)
                
                self.log_result(
                    "Generate Song - API Response",
                    True,
                    f"Song generated successfully: '{song_data['title']}'",
                    {"song_id": song_data["id"], "title": song_data["title"]}
                )
                return True
                
            else:
                error_detail = response.text
                self.log_result(
                    "Generate Song - API Response",
                    False,
                    f"HTTP {response.status_code}: {error_detail}"
                )
                return False
                
        except requests.exceptions.Timeout:
            self.log_result(
                "Generate Song - API Response",
                False,
                "Request timeout (>30s) - AI generation taking too long"
            )
            return False
        except Exception as e:
            self.log_result(
                "Generate Song - API Response",
                False,
                f"Request failed: {str(e)}"
            )
            return False
    
    def test_get_songs(self):
        """Test GET /api/songs endpoint"""
        print("\n=== Testing Get All Songs API ===")
        
        try:
            print(f"Making request to: {self.base_url}/songs")
            response = requests.get(f"{self.base_url}/songs", timeout=10)
            
            print(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                songs_data = response.json()
                
                # Validate response is array
                if not isinstance(songs_data, list):
                    self.log_result(
                        "Get Songs - Response Format",
                        False,
                        f"Expected array, got {type(songs_data)}"
                    )
                    return False
                
                self.log_result(
                    "Get Songs - Response Format",
                    True,
                    f"Returned {len(songs_data)} songs"
                )
                
                # If we have songs, validate structure and sorting
                if len(songs_data) > 0:
                    # Check first song has required fields
                    first_song = songs_data[0]
                    required_fields = ["id", "title", "lyrics", "theme", "style", "verse_reference", "created_at"]
                    missing_fields = [field for field in required_fields if field not in first_song]
                    
                    if missing_fields:
                        self.log_result(
                            "Get Songs - Song Structure",
                            False,
                            f"Missing fields in song: {missing_fields}"
                        )
                    else:
                        self.log_result(
                            "Get Songs - Song Structure",
                            True,
                            "Songs have all required fields"
                        )
                    
                    # Check sorting (newest first)
                    if len(songs_data) > 1:
                        first_date = datetime.fromisoformat(songs_data[0]["created_at"].replace('Z', '+00:00'))
                        second_date = datetime.fromisoformat(songs_data[1]["created_at"].replace('Z', '+00:00'))
                        
                        if first_date >= second_date:
                            self.log_result(
                                "Get Songs - Sorting",
                                True,
                                "Songs sorted by created_at descending"
                            )
                        else:
                            self.log_result(
                                "Get Songs - Sorting",
                                False,
                                "Songs not properly sorted by created_at descending"
                            )
                
                # Check if our generated song is in the list
                if self.generated_songs:
                    generated_id = self.generated_songs[0]["id"]
                    found_song = next((song for song in songs_data if song["id"] == generated_id), None)
                    
                    if found_song:
                        self.log_result(
                            "Get Songs - Data Persistence",
                            True,
                            "Previously generated song found in database"
                        )
                    else:
                        self.log_result(
                            "Get Songs - Data Persistence",
                            False,
                            "Previously generated song not found in database"
                        )
                
                return True
                
            else:
                error_detail = response.text
                self.log_result(
                    "Get Songs - API Response",
                    False,
                    f"HTTP {response.status_code}: {error_detail}"
                )
                return False
                
        except Exception as e:
            self.log_result(
                "Get Songs - API Response",
                False,
                f"Request failed: {str(e)}"
            )
            return False
    
    def test_get_single_song(self):
        """Test GET /api/songs/{song_id} endpoint"""
        print("\n=== Testing Get Single Song API ===")
        
        # Test with valid song ID
        if self.generated_songs:
            song_id = self.generated_songs[0]["id"]
            
            try:
                print(f"Making request to: {self.base_url}/songs/{song_id}")
                response = requests.get(f"{self.base_url}/songs/{song_id}", timeout=10)
                
                print(f"Response status: {response.status_code}")
                
                if response.status_code == 200:
                    song_data = response.json()
                    
                    # Validate it's the correct song
                    if song_data["id"] == song_id:
                        self.log_result(
                            "Get Single Song - Valid ID",
                            True,
                            f"Retrieved correct song: '{song_data['title']}'"
                        )
                    else:
                        self.log_result(
                            "Get Single Song - Valid ID",
                            False,
                            f"ID mismatch: requested {song_id}, got {song_data['id']}"
                        )
                    
                    # Validate structure
                    required_fields = ["id", "title", "lyrics", "theme", "style", "verse_reference", "created_at"]
                    missing_fields = [field for field in required_fields if field not in song_data]
                    
                    if missing_fields:
                        self.log_result(
                            "Get Single Song - Structure",
                            False,
                            f"Missing fields: {missing_fields}"
                        )
                    else:
                        self.log_result(
                            "Get Single Song - Structure",
                            True,
                            "Song has all required fields"
                        )
                        
                else:
                    error_detail = response.text
                    self.log_result(
                        "Get Single Song - Valid ID",
                        False,
                        f"HTTP {response.status_code}: {error_detail}"
                    )
                    
            except Exception as e:
                self.log_result(
                    "Get Single Song - Valid ID",
                    False,
                    f"Request failed: {str(e)}"
                )
        
        # Test with invalid song ID (404 case)
        try:
            invalid_id = "invalid-song-id-12345"
            print(f"Making request to: {self.base_url}/songs/{invalid_id}")
            response = requests.get(f"{self.base_url}/songs/{invalid_id}", timeout=10)
            
            print(f"Response status: {response.status_code}")
            
            if response.status_code == 404:
                self.log_result(
                    "Get Single Song - Invalid ID (404)",
                    True,
                    "Correctly returned 404 for invalid song ID"
                )
            else:
                self.log_result(
                    "Get Single Song - Invalid ID (404)",
                    False,
                    f"Expected 404, got {response.status_code}"
                )
                
        except Exception as e:
            self.log_result(
                "Get Single Song - Invalid ID (404)",
                False,
                f"Request failed: {str(e)}"
            )
    
    def test_multiple_song_generation(self):
        """Test generating multiple songs to verify persistence"""
        print("\n=== Testing Multiple Song Generation ===")
        
        try:
            # Generate a second song with different style
            payload = {
                "theme": "Having A Mustard Seed-size Faith",
                "style": "Gospel"
            }
            
            print(f"Generating second song with style: {payload['style']}")
            response = requests.post(
                f"{self.base_url}/generate-song",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                song_data = response.json()
                self.generated_songs.append(song_data)
                
                self.log_result(
                    "Multiple Songs - Second Generation",
                    True,
                    f"Second song generated: '{song_data['title']}'"
                )
                
                # Verify different content
                if len(self.generated_songs) >= 2:
                    first_song = self.generated_songs[0]
                    second_song = self.generated_songs[1]
                    
                    if first_song["lyrics"] != second_song["lyrics"]:
                        self.log_result(
                            "Multiple Songs - Content Variation",
                            True,
                            "Songs have different lyrics content"
                        )
                    else:
                        self.log_result(
                            "Multiple Songs - Content Variation",
                            False,
                            "Songs have identical lyrics (unexpected)"
                        )
                        
                    if first_song["style"] != second_song["style"]:
                        self.log_result(
                            "Multiple Songs - Style Variation",
                            True,
                            f"Songs have different styles: '{first_song['style']}' vs '{second_song['style']}'"
                        )
                
            else:
                self.log_result(
                    "Multiple Songs - Second Generation",
                    False,
                    f"Failed to generate second song: HTTP {response.status_code}"
                )
                
        except Exception as e:
            self.log_result(
                "Multiple Songs - Second Generation",
                False,
                f"Request failed: {str(e)}"
            )
    
    def run_all_tests(self):
        """Run all backend tests"""
        print(f"🎵 Starting Backend API Tests for Mustard Seed Faith Song Generator")
        print(f"Backend URL: {self.base_url}")
        print("=" * 70)
        
        # Test in logical order
        self.test_generate_song()
        time.sleep(1)  # Brief pause between tests
        
        self.test_get_songs()
        time.sleep(1)
        
        self.test_get_single_song()
        time.sleep(1)
        
        self.test_multiple_song_generation()
        time.sleep(1)
        
        # Final verification - get all songs again
        self.test_get_songs()
        
        # Print summary
        print("\n" + "=" * 70)
        print("🎵 BACKEND TEST SUMMARY")
        print("=" * 70)
        
        total_tests = len(self.test_results)
        passed_tests = len([r for r in self.test_results if r["success"]])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print("\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"  - {result['test']}: {result['message']}")
        
        print(f"\nGenerated {len(self.generated_songs)} songs during testing")
        for i, song in enumerate(self.generated_songs, 1):
            print(f"  {i}. '{song['title']}' (ID: {song['id'][:8]}...)")
        
        return failed_tests == 0

if __name__ == "__main__":
    tester = BackendTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)