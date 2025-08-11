#!/usr/bin/env python3
"""
Comprehensive API Test Suite for FunTime Cardiff Activities Platform

This test suite validates all API endpoints to ensure they work correctly.
It tests authentication, activities, comments, user management, and questionnaire functionality.

Usage:
    python api_test_comprehensive.py

Requirements:
    pip install requests pytest pytest-html colorama

Author: Claude AI Assistant
"""

import requests
import json
import time
import sys
from datetime import datetime
import os

# Simple color output without colorama
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    BOLD = '\033[1m'
    END = '\033[0m'

class Fore:
    GREEN = Colors.GREEN
    RED = Colors.RED
    BLUE = Colors.BLUE
    YELLOW = Colors.YELLOW

class Style:
    BRIGHT = Colors.BOLD

class Back:
    BLUE = '\033[44m'

class APITester:
    def __init__(self, base_url='http://localhost:8000'):
        self.base_url = base_url
        self.session = requests.Session()
        self.access_token = None
        self.refresh_token = None
        self.test_user_id = None
        self.test_activity_id = None
        self.test_comment_id = None
        self.results = {
            'passed': 0,
            'failed': 0,
            'errors': []
        }
        
    def log_success(self, message):
        print(f"{Fore.GREEN}✓ {message}{Colors.END}")
        self.results['passed'] += 1
        
    def log_failure(self, message, details=None):
        print(f"{Fore.RED}✗ {message}{Colors.END}")
        if details:
            print(f"{Fore.YELLOW}  Details: {details}{Colors.END}")
        self.results['failed'] += 1
        self.results['errors'].append({'message': message, 'details': details})
        
    def log_info(self, message):
        print(f"{Fore.BLUE}ℹ {message}{Colors.END}")
        
    def log_warning(self, message):
        print(f"{Fore.YELLOW}⚠ {message}{Colors.END}")

    def set_auth_header(self, token=None):
        """Set authorization header for authenticated requests"""
        if token or self.access_token:
            self.session.headers.update({
                'Authorization': f'Bearer {token or self.access_token}'
            })
        else:
            self.session.headers.pop('Authorization', None)

    def test_server_connection(self):
        """Test basic server connectivity"""
        print(f"\n{Style.BRIGHT}=== Testing Server Connection ===")
        try:
            response = self.session.get(f"{self.base_url}/admin/", timeout=10)
            if response.status_code in [200, 302, 404]:  # Any of these means server is running
                self.log_success("Server is running and accessible")
                return True
            else:
                self.log_failure(f"Server responded with status {response.status_code}")
                return False
        except requests.ConnectionError:
            self.log_failure("Cannot connect to server. Make sure Django server is running on localhost:8000")
            return False
        except Exception as e:
            self.log_failure(f"Unexpected error connecting to server: {str(e)}")
            return False

    def test_authentication_endpoints(self):
        """Test all authentication-related endpoints"""
        print(f"\n{Style.BRIGHT}=== Testing Authentication Endpoints ===")
        
        # Test user registration
        self.log_info("Testing user registration...")
        test_user_data = {
            'username': f'testuser_{int(time.time())}',
            'email': f'test_{int(time.time())}@example.com',
            'password': 'TestPassword123!',
            'first_name': 'Test',
            'last_name': 'User'
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/api/users/register/",
                json=test_user_data
            )
            
            if response.status_code == 201:
                self.log_success("User registration successful")
                self.test_username = test_user_data['username']
                self.test_password = test_user_data['password']
            else:
                self.log_failure(f"User registration failed: {response.status_code}", response.text)
                return False
                
        except Exception as e:
            self.log_failure(f"Error during registration: {str(e)}")
            return False

        # Test user login
        self.log_info("Testing user login...")
        try:
            login_data = {
                'email': test_user_data['email'],  # Use email instead of username
                'password': self.test_password
            }
            
            response = self.session.post(
                f"{self.base_url}/api/users/token/",
                json=login_data
            )
            
            if response.status_code == 200:
                token_data = response.json()
                if 'access' in token_data and 'refresh' in token_data:
                    self.access_token = token_data['access']
                    self.refresh_token = token_data['refresh']
                    self.set_auth_header()
                    self.log_success("User login successful - tokens received")
                else:
                    self.log_failure("Login successful but tokens missing")
                    return False
            else:
                self.log_failure(f"User login failed: {response.status_code}", response.text)
                return False
                
        except Exception as e:
            self.log_failure(f"Error during login: {str(e)}")
            return False

        # Test token refresh
        self.log_info("Testing token refresh...")
        try:
            refresh_data = {'refresh': self.refresh_token}
            
            response = self.session.post(
                f"{self.base_url}/api/users/refresh/",
                json=refresh_data
            )
            
            if response.status_code == 200:
                token_data = response.json()
                if 'access' in token_data:
                    self.access_token = token_data['access']
                    self.set_auth_header()
                    self.log_success("Token refresh successful")
                else:
                    self.log_failure("Token refresh response missing access token")
            else:
                self.log_failure(f"Token refresh failed: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_failure(f"Error during token refresh: {str(e)}")

        return True

    def test_activity_endpoints(self):
        """Test all activity-related endpoints"""
        print(f"\n{Style.BRIGHT}=== Testing Activity Endpoints ===")
        
        # Test get all activities
        self.log_info("Testing get all activities...")
        try:
            # Remove auth header for public endpoint
            temp_auth = self.session.headers.get('Authorization')
            self.session.headers.pop('Authorization', None)
            
            response = self.session.get(f"{self.base_url}/api/activities/")
            
            # Restore auth header
            if temp_auth:
                self.session.headers['Authorization'] = temp_auth
            
            if response.status_code == 200:
                activities = response.json()
                if isinstance(activities, list) and len(activities) > 0:
                    self.log_success(f"Retrieved {len(activities)} activities")
                    self.test_activity_id = activities[0]['id']  # Store first activity ID for other tests
                else:
                    self.log_warning("No activities found in database")
                    self.test_activity_id = 1  # Fallback ID
            else:
                self.log_failure(f"Failed to get activities: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_failure(f"Error getting activities: {str(e)}")

        # Test get specific activity
        if self.test_activity_id:
            self.log_info(f"Testing get specific activity (ID: {self.test_activity_id})...")
            try:
                response = self.session.get(f"{self.base_url}/api/activities/{self.test_activity_id}/")
                
                if response.status_code == 200:
                    activity = response.json()
                    if 'id' in activity:
                        self.log_success("Retrieved specific activity successfully")
                    else:
                        self.log_failure("Activity response missing required fields")
                else:
                    self.log_failure(f"Failed to get specific activity: {response.status_code}", response.text)
                    
            except Exception as e:
                self.log_failure(f"Error getting specific activity: {str(e)}")

        # Test get activity recommendations
        if self.test_activity_id:
            self.log_info(f"Testing activity recommendations...")
            try:
                response = self.session.get(f"{self.base_url}/api/activities/{self.test_activity_id}/recommendations/")
                
                if response.status_code == 200:
                    recommendations = response.json()
                    if isinstance(recommendations, list):
                        self.log_success(f"Retrieved {len(recommendations)} recommendations")
                    else:
                        self.log_failure("Recommendations response is not a list")
                else:
                    self.log_failure(f"Failed to get recommendations: {response.status_code}", response.text)
                    
            except Exception as e:
                self.log_failure(f"Error getting recommendations: {str(e)}")

        # Test activity interactions (requires authentication)
        if self.access_token and self.test_activity_id:
            
            # Test like activity
            self.log_info("Testing like activity...")
            try:
                response = self.session.post(f"{self.base_url}/api/activities/{self.test_activity_id}/like/")
                
                if response.status_code == 200:
                    like_data = response.json()
                    if 'liked' in like_data:
                        self.log_success(f"Activity like successful - liked: {like_data['liked']}")
                    else:
                        self.log_failure("Like response missing 'liked' field")
                else:
                    self.log_failure(f"Failed to like activity: {response.status_code}", response.text)
                    
            except Exception as e:
                self.log_failure(f"Error liking activity: {str(e)}")

            # Test bookmark activity
            self.log_info("Testing bookmark activity...")
            try:
                response = self.session.post(f"{self.base_url}/api/activities/{self.test_activity_id}/bookmark/")
                
                if response.status_code == 200:
                    bookmark_data = response.json()
                    if 'bookmarked' in bookmark_data:
                        self.log_success(f"Activity bookmark successful - bookmarked: {bookmark_data['bookmarked']}")
                    else:
                        self.log_failure("Bookmark response missing 'bookmarked' field")
                else:
                    self.log_failure(f"Failed to bookmark activity: {response.status_code}", response.text)
                    
            except Exception as e:
                self.log_failure(f"Error bookmarking activity: {str(e)}")

            # Test personalized recommendations
            self.log_info("Testing personalized recommendations...")
            try:
                response = self.session.get(f"{self.base_url}/api/activities/personalized/")
                
                if response.status_code == 200:
                    recommendations = response.json()
                    if isinstance(recommendations, list):
                        self.log_success(f"Retrieved {len(recommendations)} personalized recommendations")
                    else:
                        self.log_failure("Personalized recommendations response is not a list")
                else:
                    self.log_failure(f"Failed to get personalized recommendations: {response.status_code}", response.text)
                    
            except Exception as e:
                self.log_failure(f"Error getting personalized recommendations: {str(e)}")

    def test_comment_endpoints(self):
        """Test all comment-related endpoints"""
        print(f"\n{Style.BRIGHT}=== Testing Comment Endpoints ===")
        
        if not self.access_token:
            self.log_failure("Cannot test comments - no authentication token")
            return

        if not self.test_activity_id:
            self.log_failure("Cannot test comments - no activity ID available")
            return

        # Test get activity comments
        self.log_info("Testing get activity comments...")
        try:
            response = self.session.get(f"{self.base_url}/api/activities/{self.test_activity_id}/comments/")
            
            if response.status_code == 200:
                comments = response.json()
                if isinstance(comments, list):
                    self.log_success(f"Retrieved {len(comments)} comments for activity")
                else:
                    self.log_failure("Comments response is not a list")
            else:
                self.log_failure(f"Failed to get activity comments: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_failure(f"Error getting activity comments: {str(e)}")

        # Test add comment to activity
        self.log_info("Testing add comment to activity...")
        try:
            comment_data = {
                'content': 'This is a test comment created by the API test suite.'
            }
            
            response = self.session.post(
                f"{self.base_url}/api/activities/{self.test_activity_id}/comments/",
                json=comment_data
            )
            
            if response.status_code == 201:
                comment = response.json()
                if 'id' in comment and 'content' in comment:
                    self.test_comment_id = comment['id']
                    self.log_success("Comment added successfully")
                else:
                    self.log_failure("Comment response missing required fields")
            else:
                self.log_failure(f"Failed to add comment: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_failure(f"Error adding comment: {str(e)}")

        # Test update comment
        if self.test_comment_id:
            self.log_info("Testing update comment...")
            try:
                update_data = {
                    'content': 'This is an updated test comment.'
                }
                
                response = self.session.patch(
                    f"{self.base_url}/api/comments/{self.test_comment_id}/",
                    json=update_data
                )
                
                if response.status_code == 200:
                    updated_comment = response.json()
                    if updated_comment.get('content') == update_data['content']:
                        self.log_success("Comment updated successfully")
                    else:
                        self.log_failure("Comment update did not apply correctly")
                else:
                    self.log_failure(f"Failed to update comment: {response.status_code}", response.text)
                    
            except Exception as e:
                self.log_failure(f"Error updating comment: {str(e)}")

        # Test reply to comment
        if self.test_comment_id:
            self.log_info("Testing reply to comment...")
            try:
                reply_data = {
                    'content': 'This is a test reply to the comment.'
                }
                
                response = self.session.post(
                    f"{self.base_url}/api/comments/{self.test_comment_id}/reply/",
                    json=reply_data
                )
                
                if response.status_code == 201:
                    reply = response.json()
                    if 'id' in reply and 'content' in reply:
                        self.log_success("Comment reply added successfully")
                    else:
                        self.log_failure("Reply response missing required fields")
                else:
                    self.log_failure(f"Failed to add reply: {response.status_code}", response.text)
                    
            except Exception as e:
                self.log_failure(f"Error adding reply: {str(e)}")

        # Test delete comment (cleanup)
        if self.test_comment_id:
            self.log_info("Testing delete comment...")
            try:
                response = self.session.delete(f"{self.base_url}/api/comments/{self.test_comment_id}/")
                
                if response.status_code == 204:
                    self.log_success("Comment deleted successfully")
                else:
                    self.log_failure(f"Failed to delete comment: {response.status_code}", response.text)
                    
            except Exception as e:
                self.log_failure(f"Error deleting comment: {str(e)}")

    def test_user_profile_endpoints(self):
        """Test user profile and status endpoints"""
        print(f"\n{Style.BRIGHT}=== Testing User Profile Endpoints ===")
        
        if not self.access_token:
            self.log_failure("Cannot test user profile - no authentication token")
            return

        # Test get user profile
        self.log_info("Testing get user profile...")
        try:
            response = self.session.get(f"{self.base_url}/api/users/profile/")
            
            if response.status_code == 200:
                profile = response.json()
                if 'username' in profile:
                    self.log_success("User profile retrieved successfully")
                else:
                    self.log_failure("Profile response missing required fields")
            else:
                self.log_failure(f"Failed to get user profile: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_failure(f"Error getting user profile: {str(e)}")

        # Test update user profile
        self.log_info("Testing update user profile...")
        try:
            profile_data = {
                'bio': 'Updated bio from API test suite',
                'is_profile_public': True
            }
            
            response = self.session.patch(
                f"{self.base_url}/api/users/profile/",
                json=profile_data
            )
            
            if response.status_code == 200:
                result = response.json()
                if 'message' in result:
                    self.log_success("User profile updated successfully")
                else:
                    self.log_failure("Profile update response missing message")
            else:
                self.log_failure(f"Failed to update user profile: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_failure(f"Error updating user profile: {str(e)}")

        # Test get user status
        self.log_info("Testing get user status...")
        try:
            response = self.session.get(f"{self.base_url}/api/users/status/")
            
            if response.status_code == 200:
                status_data = response.json()
                self.log_success("User status retrieved successfully")
            else:
                self.log_failure(f"Failed to get user status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_failure(f"Error getting user status: {str(e)}")

        # Test update user status
        self.log_info("Testing update user status...")
        try:
            status_data = {
                'completed_questionnaire': True
            }
            
            response = self.session.patch(
                f"{self.base_url}/api/users/status/",
                json=status_data
            )
            
            if response.status_code == 200:
                result = response.json()
                if 'message' in result:
                    self.log_success("User status updated successfully")
                else:
                    self.log_failure("Status update response missing message")
            else:
                self.log_failure(f"Failed to update user status: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_failure(f"Error updating user status: {str(e)}")

    def test_questionnaire_endpoints(self):
        """Test questionnaire-related endpoints"""
        print(f"\n{Style.BRIGHT}=== Testing Questionnaire Endpoints ===")
        
        # Test get questionnaire questions (public endpoint)
        self.log_info("Testing get questionnaire questions...")
        try:
            # Remove auth header for public endpoint
            temp_auth = self.session.headers.get('Authorization')
            self.session.headers.pop('Authorization', None)
            
            response = self.session.get(f"{self.base_url}/api/users/questionnaire/")
            
            # Restore auth header
            if temp_auth:
                self.session.headers['Authorization'] = temp_auth
            
            if response.status_code == 200:
                questions = response.json()
                if isinstance(questions, list) and len(questions) > 0:
                    self.log_success(f"Retrieved {len(questions)} questionnaire questions")
                    self.test_questions = questions  # Store for answer submission
                else:
                    self.log_warning("No questionnaire questions found")
            else:
                self.log_failure(f"Failed to get questionnaire questions: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_failure(f"Error getting questionnaire questions: {str(e)}")

        if not self.access_token:
            self.log_failure("Cannot test questionnaire answers - no authentication token")
            return

        # Test submit questionnaire answers
        if hasattr(self, 'test_questions') and self.test_questions:
            self.log_info("Testing submit questionnaire answers...")
            try:
                # Create sample answers for the first few questions
                sample_answers = []
                for i, question in enumerate(self.test_questions[:3]):  # Test with first 3 questions
                    sample_answers.append({
                        'question_id': question['id'],
                        'answer': f'Test answer {i+1}'
                    })
                
                answers_data = {
                    'answers': sample_answers
                }
                
                response = self.session.post(
                    f"{self.base_url}/api/users/questionnaire/submit_answers/",
                    json=answers_data
                )
                
                if response.status_code == 201:
                    result = response.json()
                    if 'message' in result and 'answers_saved' in result:
                        self.log_success(f"Questionnaire answers submitted - {result['answers_saved']} answers saved")
                    else:
                        self.log_failure("Submit answers response missing required fields")
                else:
                    self.log_failure(f"Failed to submit questionnaire answers: {response.status_code}", response.text)
                    
            except Exception as e:
                self.log_failure(f"Error submitting questionnaire answers: {str(e)}")

        # Test get user answers
        self.log_info("Testing get user questionnaire answers...")
        try:
            response = self.session.get(f"{self.base_url}/api/users/questionnaire/user_answers/")
            
            if response.status_code == 200:
                user_answers = response.json()
                if isinstance(user_answers, list):
                    self.log_success(f"Retrieved {len(user_answers)} user answers")
                else:
                    self.log_failure("User answers response is not a list")
            else:
                self.log_failure(f"Failed to get user answers: {response.status_code}", response.text)
                
        except Exception as e:
            self.log_failure(f"Error getting user answers: {str(e)}")

    def test_swagger_documentation(self):
        """Test Swagger API documentation endpoints"""
        print(f"\n{Style.BRIGHT}=== Testing API Documentation ===")
        
        # Test Swagger JSON
        self.log_info("Testing Swagger JSON endpoint...")
        try:
            response = self.session.get(f"{self.base_url}/swagger.json")
            
            if response.status_code == 200:
                swagger_data = response.json()
                if 'swagger' in swagger_data or 'openapi' in swagger_data:
                    self.log_success("Swagger JSON documentation available")
                else:
                    self.log_failure("Swagger JSON response invalid format")
            else:
                self.log_failure(f"Swagger JSON not accessible: {response.status_code}")
                
        except Exception as e:
            self.log_failure(f"Error accessing Swagger JSON: {str(e)}")

        # Test Swagger UI
        self.log_info("Testing Swagger UI endpoint...")
        try:
            response = self.session.get(f"{self.base_url}/swagger/")
            
            if response.status_code == 200:
                if 'swagger' in response.text.lower():
                    self.log_success("Swagger UI accessible")
                else:
                    self.log_failure("Swagger UI response doesn't contain expected content")
            else:
                self.log_failure(f"Swagger UI not accessible: {response.status_code}")
                
        except Exception as e:
            self.log_failure(f"Error accessing Swagger UI: {str(e)}")

    def run_all_tests(self):
        """Run all API tests"""
        print(f"{Style.BRIGHT}{Back.BLUE} FunTime API Comprehensive Test Suite ")
        print(f"{Style.BRIGHT}Starting tests at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        # Test server connectivity first
        if not self.test_server_connection():
            print(f"\n{Fore.RED}{Style.BRIGHT}❌ Cannot connect to server. Please ensure Django development server is running.")
            print(f"{Fore.YELLOW}💡 Run: python manage.py runserver")
            return False

        # Run all test suites
        self.test_authentication_endpoints()
        self.test_activity_endpoints()
        self.test_comment_endpoints()
        self.test_user_profile_endpoints()
        self.test_questionnaire_endpoints()
        self.test_swagger_documentation()
        
        # Print summary
        self.print_summary()
        
        return self.results['failed'] == 0

    def print_summary(self):
        """Print test results summary"""
        total_tests = self.results['passed'] + self.results['failed']
        
        print(f"\n{Style.BRIGHT}{'=' * 60}")
        print(f"{Style.BRIGHT}TEST SUMMARY")
        print(f"{'=' * 60}")
        
        print(f"Total Tests: {total_tests}")
        print(f"{Fore.GREEN}Passed: {self.results['passed']}")
        print(f"{Fore.RED}Failed: {self.results['failed']}")
        
        if self.results['failed'] == 0:
            print(f"\n{Fore.GREEN}{Style.BRIGHT}🎉 ALL TESTS PASSED! Your API is working correctly.")
        else:
            print(f"\n{Fore.RED}{Style.BRIGHT}❌ SOME TESTS FAILED")
            print(f"{Fore.YELLOW}Failed Tests:")
            for i, error in enumerate(self.results['errors'], 1):
                print(f"{i}. {error['message']}")
                if error['details']:
                    print(f"   Details: {error['details'][:200]}")
        
        success_rate = (self.results['passed'] / total_tests) * 100 if total_tests > 0 else 0
        print(f"\n{Style.BRIGHT}Success Rate: {success_rate:.1f}%")
        
        print(f"\n{Style.BRIGHT}Test completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


def main():
    """Main function to run the test suite"""
    
    # Check if server URL is provided
    base_url = 'http://localhost:8000'
    if len(sys.argv) > 1:
        base_url = sys.argv[1]
    
    print(f"Testing API at: {base_url}")
    
    # Create and run tester
    tester = APITester(base_url)
    success = tester.run_all_tests()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()