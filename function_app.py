import azure.functions as func
import logging
import uuid
import os
import time
import json
from dotenv import load_dotenv
from azure.servicebus import ServiceBusClient, ServiceBusMessage

load_dotenv()

CONNECTION_STR = os.getenv("CONNECTION_STR")
QUEUE_NAME = os.getenv("QUEUE_NAME")

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

@app.route(route="http_trigger")
def http_trigger(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Python HTTP trigger function processed a request.')
    logging.info(f"CONNECTION_STR: {CONNECTION_STR}")
    logging.info(f"QUEUE_NAME: {QUEUE_NAME}")

    name = req.params.get('name')
    if not name:
        try:
            req_body = req.get_json()
        except ValueError:
            pass
        else:
            name = req_body.get('name')

    if name:
        return func.HttpResponse(f"Hello, {name}. This HTTP triggered function executed successfully.")
    else:
        return func.HttpResponse(
             "This HTTP triggered function executed successfully. Pass a name in the query string or in the request body for a personalized response.",
             status_code=200
        )

@app.route(route="send_to_queue", auth_level=func.AuthLevel.ANONYMOUS)
def send_to_queue(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("HTTP trigger: sending message to Service Bus")

    try:
        body = req.get_json()
    except ValueError:
        return func.HttpResponse(
            "Invalid JSON body",
            status_code=400
        )
    
    message_payload = {
        "id": str(uuid.uuid4()),
        "data": body
    }

    try:
        with ServiceBusClient.from_connection_string(CONNECTION_STR) as client:
            with client.get_queue_sender(queue_name=QUEUE_NAME) as sender:
                message = ServiceBusMessage(
                    json.dumps(message_payload),
                    content_type="application/json",
                    message_id=message_payload["id"],
                    subject="doc-processing"
                )
                sender.send_messages(message)

        return func.HttpResponse(
            json.dumps({"status": "sent", "id": message_payload["id"]}),
            status_code=200,
            mimetype="application/json"
        )
    
    except Exception as e:
        logging.error(f"Failed to send message: {e}")
        return func.HttpResponse(
            "Failed to send message",
            status_code=500
        )
    


@app.service_bus_queue_trigger(arg_name="azservicebus", queue_name="doc-processing-queue",
                               connection="CONNECTION_STR") 
def servicebus_trigger(azservicebus: func.ServiceBusMessage):
    # logging.info('Python ServiceBus Queue trigger processed a message: %s',
    #             azservicebus.get_body().decode('utf-8'))
    try:
        body = azservicebus.get_body().decode('utf-8')
        data = json.loads(body)

        logging.info(f"🚀 START processing message ID: {data.get('id')}")
        logging.info(f"Payload: {data.get('data')}")

        logging.info("😴 Sleeping for 30 seconds...")
        time.sleep(30)

        logging.info(f"✅ Finished processing message ID: {data.get('id')}")

        # logging.info(f"Received message ID: {data.get('id')}")
        # logging.info(f"Payload: {data.get('data')}")
        # logging.info(f"Processing completed successfully")
    
    except Exception as e:
        logging.error(f"Error processing message: {e}")
        raise