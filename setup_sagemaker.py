#!/usr/bin/env python3
"""
SageMaker Setup Script for SmartyDoc

This script helps you set up AWS SageMaker endpoints for SmartyDoc.
It creates both LLM and embedding endpoints using SageMaker JumpStart.
"""

import boto3
import time
import json
import argparse
from botocore.exceptions import ClientError

def create_llm_endpoint(sagemaker_client, endpoint_name, instance_type="ml.m5.large"):
    """Create LLM endpoint using SageMaker JumpStart."""
    print(f"🚀 Creating LLM endpoint: {endpoint_name}")
    
    try:
        # Check if endpoint already exists
        try:
            response = sagemaker_client.describe_endpoint(EndpointName=endpoint_name)
            if response['EndpointStatus'] == 'InService':
                print(f"✅ LLM endpoint already exists and is running: {endpoint_name}")
                return True
            else:
                print(f"⚠️  LLM endpoint exists but status is: {response['EndpointStatus']}")
                return False
        except ClientError as e:
            if e.response['Error']['Code'] != 'ValidationException':
                raise
        
        # Create endpoint configuration
        config_name = f"{endpoint_name}-config"
        
        try:
            sagemaker_client.describe_endpoint_config(EndpointConfigName=config_name)
            print(f"✅ Endpoint configuration already exists: {config_name}")
        except ClientError:
            print(f"📝 Creating endpoint configuration: {config_name}")
            sagemaker_client.create_endpoint_config(
                EndpointConfigName=config_name,
                ProductionVariants=[{
                    'VariantName': 'primary',
                    'ModelName': 'jumpstart-dft-meta-textgeneration-llama-2-7b-f',
                    'InstanceType': instance_type,
                    'InitialInstanceCount': 1,
                    'InitialVariantWeight': 1.0
                }]
            )
        
        # Create endpoint
        print(f"🏗️  Creating endpoint: {endpoint_name}")
        sagemaker_client.create_endpoint(
            EndpointName=endpoint_name,
            EndpointConfigName=config_name,
            Tags=[
                {'Key': 'Environment', 'Value': 'SmartyDoc'},
                {'Key': 'Purpose', 'Value': 'LLM'},
                {'Key': 'CreatedBy', 'Value': 'SmartyDoc-Setup'}
            ]
        )
        
        print(f"⏳ Waiting for LLM endpoint to be ready...")
        waiter = sagemaker_client.get_waiter('endpoint_in_service')
        waiter.wait(EndpointName=endpoint_name)
        
        print(f"✅ LLM endpoint created successfully: {endpoint_name}")
        return True
        
    except Exception as e:
        print(f"❌ Error creating LLM endpoint: {e}")
        return False

def create_embedding_endpoint(sagemaker_client, endpoint_name, instance_type="ml.m5.large"):
    """Create embedding endpoint using SageMaker JumpStart."""
    print(f"🚀 Creating embedding endpoint: {endpoint_name}")
    
    try:
        # Check if endpoint already exists
        try:
            response = sagemaker_client.describe_endpoint(EndpointName=endpoint_name)
            if response['EndpointStatus'] == 'InService':
                print(f"✅ Embedding endpoint already exists and is running: {endpoint_name}")
                return True
            else:
                print(f"⚠️  Embedding endpoint exists but status is: {response['EndpointStatus']}")
                return False
        except ClientError as e:
            if e.response['Error']['Code'] != 'ValidationException':
                raise
        
        # Create endpoint configuration
        config_name = f"{endpoint_name}-config"
        
        try:
            sagemaker_client.describe_endpoint_config(EndpointConfigName=config_name)
            print(f"✅ Endpoint configuration already exists: {config_name}")
        except ClientError:
            print(f"📝 Creating endpoint configuration: {config_name}")
            sagemaker_client.create_endpoint_config(
                EndpointConfigName=config_name,
                ProductionVariants=[{
                    'VariantName': 'primary',
                    'ModelName': 'jumpstart-dft-huggingface-sentence-transformers-all-MiniLM-L6-v2',
                    'InstanceType': instance_type,
                    'InitialInstanceCount': 1,
                    'InitialVariantWeight': 1.0
                }]
            )
        
        # Create endpoint
        print(f"🏗️  Creating endpoint: {endpoint_name}")
        sagemaker_client.create_endpoint(
            EndpointName=endpoint_name,
            EndpointConfigName=config_name,
            Tags=[
                {'Key': 'Environment', 'Value': 'SmartyDoc'},
                {'Key': 'Purpose', 'Value': 'Embedding'},
                {'Key': 'CreatedBy', 'Value': 'SmartyDoc-Setup'}
            ]
        )
        
        print(f"⏳ Waiting for embedding endpoint to be ready...")
        waiter = sagemaker_client.get_waiter('endpoint_in_service')
        waiter.wait(EndpointName=endpoint_name)
        
        print(f"✅ Embedding endpoint created successfully: {endpoint_name}")
        return True
        
    except Exception as e:
        print(f"❌ Error creating embedding endpoint: {e}")
        return False

def test_endpoints(sagemaker_runtime, llm_endpoint, embedding_endpoint):
    """Test the created endpoints."""
    print(f"🧪 Testing endpoints...")
    
    try:
        # Test LLM endpoint
        print(f"📝 Testing LLM endpoint: {llm_endpoint}")
        llm_response = sagemaker_runtime.invoke_endpoint(
            EndpointName=llm_endpoint,
            ContentType='application/json',
            Body=json.dumps({"inputs": "Hello, how are you?"})
        )
        llm_result = llm_response['Body'].read().decode()
        print(f"✅ LLM endpoint working: {llm_result[:100]}...")
        
        # Test embedding endpoint
        print(f"📝 Testing embedding endpoint: {embedding_endpoint}")
        embedding_response = sagemaker_runtime.invoke_endpoint(
            EndpointName=embedding_endpoint,
            ContentType='application/json',
            Body=json.dumps({"inputs": "This is a test sentence"})
        )
        embedding_result = embedding_response['Body'].read().decode()
        print(f"✅ Embedding endpoint working: {embedding_result[:100]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing endpoints: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Setup SageMaker endpoints for SmartyDoc")
    parser.add_argument(
        "--llm-endpoint",
        default="smartydoc-llm-endpoint",
        help="Name for LLM endpoint"
    )
    parser.add_argument(
        "--embedding-endpoint",
        default="smartydoc-embedding-endpoint",
        help="Name for embedding endpoint"
    )
    parser.add_argument(
        "--instance-type",
        default="ml.m5.large",
        help="SageMaker instance type"
    )
    parser.add_argument(
        "--region",
        default="us-east-1",
        help="AWS region"
    )
    parser.add_argument(
        "--test-only",
        action="store_true",
        help="Only test existing endpoints"
    )
    
    args = parser.parse_args()
    
    print(f"🔧 Setting up SageMaker endpoints for SmartyDoc")
    print(f"📍 Region: {args.region}")
    print(f"💻 Instance Type: {args.instance_type}")
    print(f"🤖 LLM Endpoint: {args.llm_endpoint}")
    print(f"📊 Embedding Endpoint: {args.embedding_endpoint}")
    print()
    
    try:
        # Initialize AWS clients
        sagemaker_client = boto3.client('sagemaker', region_name=args.region)
        sagemaker_runtime = boto3.client('sagemaker-runtime', region_name=args.region)
        
        if args.test_only:
            # Only test existing endpoints
            success = test_endpoints(sagemaker_runtime, args.llm_endpoint, args.embedding_endpoint)
        else:
            # Create endpoints
            llm_success = create_llm_endpoint(sagemaker_client, args.llm_endpoint, args.instance_type)
            embedding_success = create_embedding_endpoint(sagemaker_client, args.embedding_endpoint, args.instance_type)
            
            if llm_success and embedding_success:
                # Test endpoints
                test_success = test_endpoints(sagemaker_runtime, args.llm_endpoint, args.embedding_endpoint)
                
                if test_success:
                    print()
                    print("🎉 SageMaker setup completed successfully!")
                    print()
                    print("📋 Next steps:")
                    print(f"1. Set environment variables:")
                    print(f"   export SAGEMAKER_LLM_ENDPOINT=\"{args.llm_endpoint}\"")
                    print(f"   export SAGEMAKER_EMBEDDING_ENDPOINT=\"{args.embedding_endpoint}\"")
                    print(f"   export AWS_DEFAULT_REGION=\"{args.region}\"")
                    print()
                    print("2. Run SmartyDoc with SageMaker:")
                    print("   PGPT_PROFILES=sagemaker python3 -m smarty_doc")
                else:
                    print("❌ Endpoints created but testing failed")
            else:
                print("❌ Failed to create endpoints")
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        print()
        print("💡 Make sure you have:")
        print("   - AWS credentials configured")
        print("   - Proper IAM permissions for SageMaker")
        print("   - AWS CLI installed: pip install awscli")

if __name__ == "__main__":
    main()
