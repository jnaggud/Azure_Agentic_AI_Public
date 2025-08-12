#!/usr/bin/env python3
"""Script to send test requests to the dockerized Azure Agentic AI system."""

import redis
import time
import sys

def send_test_request(skill="Python", redis_host="localhost", redis_port=6379):
    """Send a test staffing request to Redis."""
    try:
        # Connect to Redis
        r = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)
        
        # Test connection
        r.ping()
        print(f"✅ Connected to Redis at {redis_host}:{redis_port}")
        
        # Send test request
        request_data = {
            "skill": skill,
            "timestamp": time.time()
        }
        
        message_id = r.xadd('staffing_requests', request_data)
        print(f"✅ Sent request for '{skill}' skill")
        print(f"   Message ID: {message_id}")
        
        # Wait a moment for processing
        print("⏳ Waiting 10 seconds for processing...")
        time.sleep(10)
        
        # Check for results
        results = r.xrange('staffing_results', count=5)
        if results:
            print(f"✅ Found {len(results)} recent results:")
            for msg_id, data in results[-3:]:  # Show last 3 results
                print(f"   {data.get('request_id', 'N/A')}: {data.get('result', 'N/A')}")
        else:
            print("❌ No results found yet")
            
    except redis.ConnectionError:
        print(f"❌ Could not connect to Redis at {redis_host}:{redis_port}")
        print("   Make sure Redis is running with: docker-compose up redis")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    skill = sys.argv[1] if len(sys.argv) > 1 else "Python"
    redis_host = sys.argv[2] if len(sys.argv) > 2 else "localhost"
    
    print(f"🚀 Testing Azure Agentic AI with skill: {skill}")
    send_test_request(skill, redis_host)
