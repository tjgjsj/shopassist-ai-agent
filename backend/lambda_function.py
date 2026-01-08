import json
import boto3
from botocore.exceptions import ClientError

# Initialize Clients
dynamodb = boto3.resource('dynamodb')
bedrock = boto3.client('bedrock-runtime')

TABLE_NAME = "ShopOrders"
MODEL_ID = "anthropic.claude-3-sonnet-20240229-v1:0" # Verify your model ID

# 1. Define the Tool (The ability we give the AI)
tool_config = {
    "tools": [
        {
            "toolSpec": {
                "name": "get_order_details",
                "description": "Retrieve the status and delivery date of an order based on the Order ID.",
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {
                            "order_id": {
                                "type": "string",
                                "description": "The order ID, e.g., ORD-123"
                            }
                        },
                        "required": ["order_id"]
                    }
                }
            }
        }
    ]
}

# 2. Define the Helper Function (The actual code execution)
def get_order_details(order_id):
    table = dynamodb.Table(TABLE_NAME)
    try:
        response = table.get_item(Key={'order_id': order_id})
        if 'Item' in response:
            return json.dumps(response['Item'])
        else:
            return json.dumps({"error": "Order ID not found."})
    except Exception as e:
        return json.dumps({"error": str(e)})

# ... (Keep all imports, constants, and the 'get_order_details' function exactly the same) ...

# 3. The UPDATED Main Lambda Handler for Function URL
def lambda_handler(event, context):
    print("Received event:", json.dumps(event)) # Good for debugging in CloudWatch
    
    # --- PARSING INPUT ---
    # Check if the event comes from a Function URL (HTTP) or Console Test
    user_input = ""
    
    try:
        if 'body' in event:
            # When calling via URL, the data is inside a JSON string in the 'body'
            body_data = json.loads(event['body'])
            user_input = body_data.get('prompt')
        else:
            # When testing via Console, the data is the event itself
            user_input = event.get('prompt')
            
        if not user_input:
             return {'statusCode': 400, 'body': json.dumps({"error": "No prompt provided"})}

    except Exception as parse_error:
        return {'statusCode': 400, 'body': json.dumps({"error": f"Invalid JSON body: {str(parse_error)} "})}
    
    # --- CORE AGENT LOGIC (Identical to before) ---
    messages = [{"role": "user", "content": [{"text": user_input}]}]

    try:
        # First Call to LLM
        response = bedrock.converse(
            modelId=MODEL_ID,
            messages=messages,
            toolConfig=tool_config
        )
        
        output_message = response['output']['message']
        messages.append(output_message)
        
        stop_reason = response['stopReason']
        
        if stop_reason == 'tool_use':
            content_blocks = output_message['content']
            
            for block in content_blocks:
                if 'toolUse' in block:
                    tool_use = block['toolUse']
                    tool_name = tool_use['name']
                    tool_input = tool_use['input']
                    tool_use_id = tool_use['toolUseId']
                    
                    if tool_name == 'get_order_details':
                        order_data = get_order_details(tool_input['order_id'])
                        
                        tool_result_message = {
                            "role": "user",
                            "content": [
                                {
                                    "toolResult": {
                                        "toolUseId": tool_use_id,
                                        "content": [{"json": json.loads(order_data)}]
                                    }
                                }
                            ]
                        }
                        messages.append(tool_result_message)
            
            # Second Call to LLM
            final_response = bedrock.converse(
                modelId=MODEL_ID,
                messages=messages,
                toolConfig=tool_config
            )
            
            final_text = final_response['output']['message']['content'][0]['text']
            
            # Return HTTP 200 for the URL caller
            return {
                'statusCode': 200,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({"response": final_text})
            }

        else:
            return {
                'statusCode': 200,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({"response": output_message['content'][0]['text']})
            }

    except Exception as e:
        return {
            'statusCode': 500, 
            'body': json.dumps({"error": str(e)})
        }