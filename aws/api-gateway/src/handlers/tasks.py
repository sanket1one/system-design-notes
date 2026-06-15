import json, os, uuid, boto3
from boto3.dynamodb.conditions import Key

TABLE_NAME = os.environ.get("TABLE_NAME", "tasks")

# Initialze DynamoDb resource
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)

def handler(event, context):
    http_method = event["requestContext"]["https"]["method"]
    route_key = event["requestContext"]["http"]["routeKey"]
    path_parameters = event.get("pathParameters", {}) or {}

    try:
        # 1. CREATE POST /tasks
        if http_method == "POST":
            body = json.loads(event.get("body", "{}"))
            task_id = str(uuid.uuid4())

            item = {
                "id": task_id,
                "title": body.get("title", "Untitled task"),
                "description": body.get("description", ""),
                "status": body.get("status", "PENDING")
            }
            table.put_item(Item=item)
            return build_response(201, item)

        elif http_method == "GET":
            task_id = path_parameters.get("id")
            if task_id:
                response = table.get_item(Key={"id": task_id})
                if "Item" not in response:
                    return build_response(404, {"error": "Task not found"}) 
                return build_response(200, response["Item"])
            else:
                response = table.scan()
                return build_response(200, response.get("Items", [])) 
        
        elif http_method == "PUT":
            task_id = path_parameters.get("id")
            if not task_id:
                return build_response(400, {"error": "Task ID is required"})
            
            body = json.loads(event.get("body", "{}"))
            
            # Update item attributes dynamically
            response = table.update_item(
                Key={"id": task_id},
                UpdateExpression="set title = :t, description = :d, #st = :s",
                ExpressionAttributeNames={"#st": "status"}, # 'status' is a reserved keyword in DynamoDB
                ExpressionAttributeValues={
                    ":t": body.get("title", "Updated Title"),
                    ":d": body.get("description", ""),
                    ":s": body.get("status", "IN_PROGRESS")
                },
                ReturnValues="ALL_NEW"
            )
            return build_response(200, response.get("Attributes"))
        elif http_method == "DELETE":
            task_id = path_parameters.get("id")
            if not task_id:
                return build_response(400, {"error": "Missing task ID in path"})
            
            table.delete_item(Key={"id": task_id})
            return build_response(200, {"message": f"Task {task_id} deleted successfully"})
        
        return build_response(405, {"error": f"Method {http_method} not allowed"})
    except Exception as e:
        return build_response(500, {"error": str(e)})

def build_response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body)
    }