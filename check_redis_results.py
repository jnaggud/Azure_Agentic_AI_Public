#!/usr/bin/env python3
"""Script to check the results published to Redis by the staffing system."""

import redis
import json
from datetime import datetime

def main():
    # Connect to Redis
    r = redis.Redis(host='localhost', port=6379, decode_responses=True)
    
    print("=== Staffing Results from Redis ===")
    print()
    
    try:
        # Get results from the staffing_results stream
        results = r.xrange('staffing_results', count=20)
        
        if not results:
            print("No results found in the 'staffing_results' stream.")
            return
        
        print(f"Found {len(results)} results:")
        print("-" * 80)
        
        for msg_id, data in results:
            print(f"Message ID: {msg_id}")
            print(f"Request ID: {data.get('request_id', 'N/A')}")
            print(f"Result: {data.get('result', 'N/A')}")
            
            # Convert timestamp if available
            timestamp = data.get('timestamp')
            if timestamp:
                try:
                    dt = datetime.fromtimestamp(float(timestamp))
                    print(f"Timestamp: {dt.strftime('%Y-%m-%d %H:%M:%S')}")
                except:
                    print(f"Timestamp: {timestamp}")
            
            print("-" * 80)
            
    except redis.RedisError as e:
        print(f"Redis error: {e}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()