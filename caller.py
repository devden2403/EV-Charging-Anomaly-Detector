from twilio.rest import Client
import os
from dotenv import load_dotenv

load_dotenv()

account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")
twilio_number = os.getenv("TWILIO_PHONE_NUMBER")
driver_number = os.getenv("DRIVER_PHONE_NUMBER")

client = Client(account_sid, auth_token)

def call_driver(driver_name: str, explanation: str, ngrok_url: str):

    fix_steps = """
    Please follow these steps to fix your Geotab GO device.
    Step 1. Open the Geotab Drive app on your phone.
    Step 2. Go to Settings.
    Step 3. Find the Tracking option and make sure it is turned ON.
    Step 4. If tracking was already on, unplug your device and plug it back in.
    Step 5. Wait 5 minutes and check if your charging session appears in the Depot 360 portal.
    Step 6. If the problem continues, your fleet manager will follow up with you shortly.
    """

    message = f"""
    Hello {driver_name}. This is an automated alert from your Depot 360 fleet system.
    We have detected an issue with your EV charging session.
    {explanation}
    {fix_steps}
    """

    call = client.calls.create(
        to=driver_number,
        from_=twilio_number,
        twiml=f"""
        <Response>
            <Say voice="alice">{message}</Say>
            <Gather numDigits="1" action="{ngrok_url}/handle-response" method="POST">
                <Say voice="alice">
                    Press 1 if you understood and will action these steps now.
                    Press 2 if you need help from your fleet manager.
                </Say>
            </Gather>
            <Say voice="alice">
                We did not receive your input. 
                Please contact your fleet manager directly. Goodbye.
            </Say>
        </Response>
        """
    )

    print(f"✅ Call initiated to {driver_name} at {driver_number}. SID: {call.sid}")
    return call.sid