# email_handler.py (FIXED VERSION)
import os
import imaplib
import email
from email.header import decode_header
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Configure Gemini (same way as sensor_analyzer.py)
try:
    genai.configure(api_key=GEMINI_API_KEY)
    print("✅ Gemini API configured successfully")
except Exception as e:
    print(f"❌ Gemini configuration error: {e}")

def gemini_summarize(sender, subject, body_preview):
    """
    Summarize email using Gemini API with sender, subject, and body preview
    Returns a concise summary suitable for display
    """
    # Create focused prompt for email summary
    prompt = f"""Summarize this email in 15 words or less for a smart display:
Sender: {sender}
Subject: {subject}
Preview: {body_preview}

Requirements:
- Maximum 15 words
- Include sender name and key topic
- Be concise and clear
- No quotation marks"""
    
    try:
        # Use the same method as sensor_analyzer.py
        model = genai.GenerativeModel("gemini-2.0-flash-exp")  # Updated model name
        response = model.generate_content(
            prompt,
            generation_config={
                "temperature": 0.4,
                "max_output_tokens": 50
            }
        )
        
        if response and response.text:
            summary = response.text.strip()
            # Clean up the summary
            summary = summary.replace('"', '').replace("'", '').replace('\n', ' ')
            
            # Ensure it's not too long
            if len(summary) > 120:
                summary = summary[:117] + "..."
            
            print(f"✅ Gemini summary generated: {summary}")
            return summary
        else:
            print("⚠️ Gemini response empty")
            return f"{sender}: {subject[:50]}"
        
    except Exception as e:
        print(f"❌ Gemini API error: {e}")
        # Better fallback that includes body preview
        if len(body_preview) > 50:
            return f"{sender}: {body_preview[:50]}..."
        return f"{sender}: {subject[:50]}"


def get_email_summary(max_emails=3):
    """
    Fetch and summarize unread emails from Gmail
    Returns: String with summarized emails separated by ' | '
    """
    
    # Validate credentials
    if not EMAIL_USER or not EMAIL_PASS:
        print("❌ Email credentials missing in .env")
        return "Email config error"
    
    if not GEMINI_API_KEY:
        print("❌ GEMINI_API_KEY missing in .env")
        return "API key missing"
    
    try:
        print("\n📧 Connecting to Gmail...")
        # Connect to Gmail
        mail = imaplib.IMAP4_SSL("imap.gmail.com", timeout=15)
        mail.login(EMAIL_USER, EMAIL_PASS)
        mail.select("inbox")
        
        # Search for unread emails
        status, messages = mail.search(None, 'UNSEEN')
        
        if status != "OK":
            print("❌ Email search failed")
            mail.close()
            mail.logout()
            return "Email search error"
        
        if not messages[0]:
            print("✅ No new emails found")
            mail.close()
            mail.logout()
            return "No new emails"

        # Get most recent emails
        email_ids = messages[0].split()[-max_emails:]
        summaries = []
        
        print(f"📧 Found {len(email_ids)} unread email(s)")

        for idx, email_id in enumerate(email_ids, 1):
            try:
                status, msg_data = mail.fetch(email_id, "(RFC822)")
                if status != "OK":
                    continue
                    
                msg = email.message_from_bytes(msg_data[0][1])

                # Decode subject
                subject_header = decode_header(msg["Subject"])[0]
                subject = subject_header[0]
                if isinstance(subject, bytes):
                    subject = subject.decode(subject_header[1] or 'utf-8', errors='ignore')
                
                # Clean subject
                subject = subject.strip()
                if not subject:
                    subject = "(No Subject)"

                # Extract sender name (clean format)
                from_header = msg.get("From", "Unknown")
                if "<" in from_header:
                    sender = from_header.split("<")[0].strip().strip('"')
                else:
                    sender = from_header.split("@")[0] if "@" in from_header else from_header
                
                if not sender or len(sender) < 2:
                    sender = "Unknown"

                # Extract body preview
                body_preview = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        if part.get_content_type() == "text/plain":
                            try:
                                payload = part.get_payload(decode=True)
                                if payload:
                                    body_preview = payload.decode(errors='ignore')[:300]
                                    break
                            except:
                                continue
                else:
                    try:
                        payload = msg.get_payload(decode=True)
                        if payload:
                            body_preview = payload.decode(errors='ignore')[:300]
                    except:
                        pass

                # Clean body preview
                body_preview = body_preview.replace('\n', ' ').replace('\r', ' ').strip()
                if not body_preview:
                    body_preview = subject  # Use subject if no body

                print(f"\n  📨 Email {idx}:")
                print(f"     From: {sender}")
                print(f"     Subject: {subject}")
                print(f"     Body preview: {body_preview[:60]}...")

                # Generate AI summary (now using correct SDK)
                summary = gemini_summarize(sender, subject, body_preview)
                
                summaries.append(summary)
                print(f"     ✅ Summary: {summary}")

            except Exception as e:
                print(f"  ⚠️ Error processing email {email_id}: {e}")
                continue

        mail.close()
        mail.logout()
        
        # Combine summaries
        if summaries:
            # Join with separator for display
            full_summary = " | ".join(summaries)
            
            # Ensure reasonable length for display
            if len(full_summary) > 250:
                full_summary = full_summary[:247] + "..."
            
            print(f"\n📨 Final summary ({len(summaries)} emails): {full_summary}")
            return full_summary
        else:
            print("⚠️ No emails could be processed")
            return "Email processing failed"

    except imaplib.IMAP4.error as e:
        print(f"❌ IMAP error: {e}")
        if "AUTHENTICATIONFAILED" in str(e):
            return "Email login failed - check password"
        return "Email connection error"
    except Exception as e:
        print(f"❌ Email handler error: {e}")
        import traceback
        traceback.print_exc()
        return "Email check error"


# Test function
if __name__ == "__main__":
    print("="*70)
    print("Testing Email Handler with Gemini Summarization")
    print("="*70)
    result = get_email_summary()
    print("\n" + "="*70)
    print(f"Result: {result}")
    print("="*70)