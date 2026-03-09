#!/usr/bin/env python3
"""
Production API Testing Script
Tests the AI Bharat backend API in production environment
"""

import requests
import time
import json
import sys
import argparse
from pathlib import Path

class ProductionAPITester:
    def __init__(self, api_endpoint):
        self.api_endpoint = api_endpoint.rstrip('/')
        self.upload_url = f"{self.api_endpoint}/upload"
        self.status_url_template = f"{self.api_endpoint}/status/{{job_id}}"
        
    def test_upload(self, pdf_path, language="en"):
        """Test PDF upload endpoint"""
        print(f"\n{'='*60}")
        print(f"Testing Upload: {pdf_path} (Language: {language})")
        print(f"{'='*60}")
        
        if not Path(pdf_path).exists():
            print(f"❌ Error: File not found: {pdf_path}")
            return None
        
        try:
            with open(pdf_path, 'rb') as f:
                files = {'file': (Path(pdf_path).name, f, 'application/pdf')}
                data = {'language': language}
                
                print(f"📤 Uploading to: {self.upload_url}")
                response = requests.post(self.upload_url, files=files, data=data, timeout=30)
                
                print(f"Status Code: {response.status_code}")
                
                if response.status_code == 200:
                    result = response.json()
                    job_id = result.get('job_id')
                    print(f"✅ Upload successful!")
                    print(f"Job ID: {job_id}")
                    print(f"Status: {result.get('status')}")
                    return job_id
                else:
                    print(f"❌ Upload failed!")
                    print(f"Response: {response.text}")
                    return None
                    
        except Exception as e:
            print(f"❌ Error during upload: {e}")
            return None
    
    def test_status(self, job_id, max_wait=300, poll_interval=5):
        """Test status endpoint and wait for completion"""
        print(f"\n{'='*60}")
        print(f"Testing Status: {job_id}")
        print(f"{'='*60}")
        
        status_url = self.status_url_template.format(job_id=job_id)
        start_time = time.time()
        
        while True:
            try:
                elapsed = time.time() - start_time
                if elapsed > max_wait:
                    print(f"❌ Timeout: Job did not complete within {max_wait} seconds")
                    return None
                
                print(f"🔍 Checking status... (elapsed: {int(elapsed)}s)")
                response = requests.get(status_url, timeout=10)
                
                if response.status_code == 200:
                    result = response.json()
                    status = result.get('status')
                    print(f"Status: {status}")
                    
                    if status == 'completed':
                        print(f"✅ Job completed successfully!")
                        print(f"\nOutputs:")
                        outputs = result.get('outputs', {})
                        for key, url in outputs.items():
                            print(f"  - {key}: {url}")
                        return result
                    
                    elif status == 'failed':
                        print(f"❌ Job failed!")
                        print(f"Error: {result.get('error', 'Unknown error')}")
                        return None
                    
                    elif status in ['queued', 'processing']:
                        print(f"⏳ Job is {status}... waiting {poll_interval}s")
                        time.sleep(poll_interval)
                    
                    else:
                        print(f"⚠️  Unknown status: {status}")
                        time.sleep(poll_interval)
                
                else:
                    print(f"❌ Status check failed: {response.status_code}")
                    print(f"Response: {response.text}")
                    return None
                    
            except Exception as e:
                print(f"❌ Error checking status: {e}")
                time.sleep(poll_interval)
    
    def verify_outputs(self, outputs):
        """Verify that all output files are accessible"""
        print(f"\n{'='*60}")
        print(f"Verifying Output Files")
        print(f"{'='*60}")
        
        required_outputs = ['scheme_json', 'explanation_txt', 'audio_mp3', 'poster_png', 'video_mp4']
        all_valid = True
        
        for output_key in required_outputs:
            url = outputs.get(output_key)
            if not url:
                print(f"❌ Missing output: {output_key}")
                all_valid = False
                continue
            
            try:
                print(f"🔍 Checking {output_key}...")
                response = requests.head(url, timeout=10)
                
                if response.status_code == 200:
                    size = response.headers.get('Content-Length', 'unknown')
                    content_type = response.headers.get('Content-Type', 'unknown')
                    print(f"  ✅ Accessible (Size: {size} bytes, Type: {content_type})")
                else:
                    print(f"  ❌ Not accessible (Status: {response.status_code})")
                    all_valid = False
                    
            except Exception as e:
                print(f"  ❌ Error: {e}")
                all_valid = False
        
        return all_valid
    
    def run_comprehensive_test(self, test_pdf, languages=['en', 'hi', 'ta']):
        """Run comprehensive test across multiple languages"""
        print(f"\n{'#'*60}")
        print(f"# AI Bharat Production API - Comprehensive Test")
        print(f"# API Endpoint: {self.api_endpoint}")
        print(f"# Test PDF: {test_pdf}")
        print(f"# Languages: {', '.join(languages)}")
        print(f"{'#'*60}")
        
        results = []
        
        for language in languages:
            print(f"\n\n{'='*60}")
            print(f"Testing Language: {language}")
            print(f"{'='*60}")
            
            # Upload
            job_id = self.test_upload(test_pdf, language)
            if not job_id:
                results.append({
                    'language': language,
                    'success': False,
                    'error': 'Upload failed'
                })
                continue
            
            # Wait for completion
            status_result = self.test_status(job_id)
            if not status_result:
                results.append({
                    'language': language,
                    'job_id': job_id,
                    'success': False,
                    'error': 'Processing failed or timed out'
                })
                continue
            
            # Verify outputs
            outputs_valid = self.verify_outputs(status_result.get('outputs', {}))
            
            results.append({
                'language': language,
                'job_id': job_id,
                'success': outputs_valid,
                'outputs': status_result.get('outputs', {})
            })
        
        # Print summary
        print(f"\n\n{'#'*60}")
        print(f"# Test Summary")
        print(f"{'#'*60}")
        
        successful = sum(1 for r in results if r['success'])
        total = len(results)
        
        print(f"\nTotal Tests: {total}")
        print(f"Successful: {successful}")
        print(f"Failed: {total - successful}")
        print(f"Success Rate: {(successful/total)*100:.1f}%")
        
        print(f"\nDetailed Results:")
        for result in results:
            status = "✅ PASS" if result['success'] else "❌ FAIL"
            print(f"  {status} - {result['language']}: {result.get('job_id', 'N/A')}")
            if not result['success']:
                print(f"    Error: {result.get('error', 'Unknown')}")
        
        return successful == total


def main():
    parser = argparse.ArgumentParser(description='Test AI Bharat Production API')
    parser.add_argument('--api-endpoint', required=True, help='API Gateway endpoint URL')
    parser.add_argument('--pdf', default='test.pdf', help='Path to test PDF file')
    parser.add_argument('--languages', default='en,hi,ta', help='Comma-separated list of languages to test')
    parser.add_argument('--quick', action='store_true', help='Quick test with single language (en)')
    
    args = parser.parse_args()
    
    # Parse languages
    if args.quick:
        languages = ['en']
    else:
        languages = [lang.strip() for lang in args.languages.split(',')]
    
    # Create tester
    tester = ProductionAPITester(args.api_endpoint)
    
    # Run tests
    success = tester.run_comprehensive_test(args.pdf, languages)
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
