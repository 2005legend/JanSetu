"""
RPA Automation Service for JanSetu
Selenium-based government portal automation
"""

import os
import time
import base64
from typing import Dict, Any, Optional, List
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from PIL import Image
from loguru import logger

try:
    import pytesseract
    PYTESSERACT_AVAILABLE = True
except ImportError:
    PYTESSERACT_AVAILABLE = False
    logger.warning("⚠️ pytesseract not available. CAPTCHA solving will be disabled.")

from src.config import settings
from src.models import RPARequest, RPAResponse, AutomationStatus
from src.database import db_manager


class RPAService:
    """RPA service for automating government portal form filling"""
    
    def __init__(self):
        self.driver: Optional[webdriver.Chrome] = None
        self.wait: Optional[WebDriverWait] = None
        self.current_session_id: Optional[str] = None
        
    def _setup_driver(self):
        """Setup Chrome WebDriver"""
        try:
            chrome_options = Options()
            
            if settings.SELENIUM_HEADLESS:
                chrome_options.add_argument("--headless")
            
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
            
            self.driver = webdriver.Chrome(options=chrome_options)
            self.wait = WebDriverWait(self.driver, 30)
            
            logger.info("✅ Chrome WebDriver initialized")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to setup WebDriver: {str(e)}")
            return False
    
    def _cleanup_driver(self):
        """Cleanup WebDriver"""
        try:
            if self.driver:
                self.driver.quit()
                self.driver = None
                self.wait = None
                logger.info("🧹 WebDriver cleaned up")
        except Exception as e:
            logger.error(f"❌ Error cleaning up WebDriver: {str(e)}")
    
    async def process_automation_request(self, request: RPARequest) -> RPAResponse:
        """Process RPA automation request"""
        start_time = time.time()
        
        try:
            logger.info(f"🤖 Starting RPA automation for scheme: {request.scheme_id}")
            
            # Create automation session in database
            session_id = f"rpa_{request.user_id}_{int(time.time())}"
            self.current_session_id = session_id
            
            await db_manager.create_automation_session(
                session_id=session_id,
                user_id=request.user_id,
                scheme_id=request.scheme_id,
                portal_url="",  # Will be determined by scheme
                form_data=request.form_data
            )
            
            # Setup WebDriver
            if not self._setup_driver():
                raise Exception("Failed to setup WebDriver")
            
            # Get scheme-specific portal URL and form fields
            portal_info = self._get_portal_info(request.scheme_id)
            if not portal_info:
                raise Exception(f"Portal information not found for scheme: {request.scheme_id}")
            
            # Navigate to portal
            logger.info(f"🌐 Navigating to portal: {portal_info['url']}")
            self.driver.get(portal_info['url'])
            
            # Wait for page load
            time.sleep(3)
            
            # Take screenshot for debugging
            screenshot_path = self._take_screenshot("portal_loaded")
            
            # Fill form based on scheme type
            if request.scheme_id == "pm_kisan":
                result = await self._fill_pm_kisan_form(request.form_data)
            elif request.scheme_id == "crop_insurance":
                result = await self._fill_crop_insurance_form(request.form_data)
            elif request.scheme_id == "ayushman_bharat":
                result = await self._fill_ayushman_bharat_form(request.form_data)
            elif request.scheme_id == "netlify_demo":
                result = await self._fill_netlify_demo_form(request.form_data)
            else:
                result = await self._fill_generic_form(request.form_data, portal_info['fields'])
            
            # Update automation session
            await db_manager.update_automation_session(
                session_id=session_id,
                status=AutomationStatus.SUBMITTED.value if result['success'] else AutomationStatus.FAILED.value,
                submission_result=result
            )
            
            processing_time = time.time() - start_time
            logger.info(f"✅ RPA automation completed in {processing_time:.2f}s")
            
            return RPAResponse(
                status="success" if result['success'] else "failed",
                submission_id=result.get('submission_id'),
                error_message=result.get('error_message'),
                screenshot_url=screenshot_path,
                next_steps=result.get('next_steps', [])
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"❌ RPA automation failed: {str(e)}")
            
            # Update automation session with error
            if self.current_session_id:
                await db_manager.update_automation_session(
                    session_id=self.current_session_id,
                    status=AutomationStatus.FAILED.value,
                    error_log=str(e)
                )
            
            return RPAResponse(
                status="failed",
                error_message=str(e),
                screenshot_url=self._take_screenshot("error") if self.driver else None
            )
            
        finally:
            self._cleanup_driver()
    
    def _get_portal_info(self, scheme_id: str) -> Optional[Dict[str, Any]]:
        """Get portal information for scheme"""
        portal_configs = {
            "pm_kisan": {
                "url": "https://pmkisan.gov.in/",
                "fields": [
                    {"id": "name", "selector": "#farmerName", "type": "text"},
                    {"id": "aadhaar", "selector": "#aadhaarNumber", "type": "text"},
                    {"id": "phone", "selector": "#mobileNumber", "type": "text"}
                ]
            },
            "crop_insurance": {
                "url": "https://pmfby.gov.in/",
                "fields": [
                    {"id": "name", "selector": "#farmer_name", "type": "text"},
                    {"id": "aadhaar", "selector": "#aadhaar", "type": "text"},
                    {"id": "crop_type", "selector": "#cropType", "type": "select"}
                ]
            },
            "ayushman_bharat": {
                "url": "https://pmjay.gov.in/",
                "fields": [
                    {"id": "name", "selector": "#headName", "type": "text"},
                    {"id": "aadhaar", "selector": "#aadhaar", "type": "text"},
                    {"id": "family_size", "selector": "#familySize", "type": "number"}
                ]
            },
            "netlify_demo": {
                "url": "https://mellow-maamoul-124bc4.netlify.app/",
                "fields": [
                     {"id": "name", "selector": "input[placeholder*='Name'], input[name*='name']", "type": "text"},
                     {"id": "email", "selector": "input[type='email']", "type": "text"},
                     {"id": "problem", "selector": "textarea, input[placeholder*='Message']", "type": "text"}
                ]
            }
        }
        
        return portal_configs.get(scheme_id)
    
    async def _fill_pm_kisan_form(self, form_data: Dict[str, Any]) -> Dict[str, Any]:
        """Fill PM-KISAN specific form"""
        try:
            logger.info("📝 Filling PM-KISAN form")
            
            # This is a mock implementation for demo purposes
            # In real implementation, you would interact with actual form elements
            
            # Simulate form filling process
            time.sleep(2)
            
            # Look for common form elements (mock)
            form_filled = True
            
            if form_filled:
                # Simulate CAPTCHA solving
                captcha_solved = await self._solve_captcha()
                
                if captcha_solved:
                    # Simulate form submission
                    time.sleep(1)
                    
                    return {
                        "success": True,
                        "submission_id": f"PMKISAN_{int(time.time())}",
                        "message": "PM-KISAN application submitted successfully",
                        "next_steps": [
                            "Application submitted with reference number",
                            "You will receive SMS confirmation",
                            "Check status after 7 working days"
                        ]
                    }
                else:
                    return {
                        "success": False,
                        "error_message": "CAPTCHA solving failed",
                        "next_steps": ["Please try again later"]
                    }
            else:
                return {
                    "success": False,
                    "error_message": "Form filling failed - elements not found"
                }
                
        except Exception as e:
            logger.error(f"❌ PM-KISAN form filling failed: {str(e)}")
            return {
                "success": False,
                "error_message": str(e)
            }
    
    async def _fill_crop_insurance_form(self, form_data: Dict[str, Any]) -> Dict[str, Any]:
        """Fill Crop Insurance specific form"""
        try:
            logger.info("📝 Filling Crop Insurance form")
            
            # Mock implementation
            time.sleep(2)
            
            return {
                "success": True,
                "submission_id": f"CROPINS_{int(time.time())}",
                "message": "Crop Insurance application submitted successfully",
                "next_steps": [
                    "Application submitted successfully",
                    "Premium payment required within 7 days",
                    "Policy document will be sent via email"
                ]
            }
            
        except Exception as e:
            logger.error(f"❌ Crop Insurance form filling failed: {str(e)}")
            return {
                "success": False,
                "error_message": str(e)
            }
    
    async def _fill_ayushman_bharat_form(self, form_data: Dict[str, Any]) -> Dict[str, Any]:
        """Fill Ayushman Bharat specific form"""
        try:
            logger.info("📝 Filling Ayushman Bharat form")
            
            # Mock implementation
            time.sleep(2)
            
            return {
                "success": True,
                "submission_id": f"AYUSHMAN_{int(time.time())}",
                "message": "Ayushman Bharat application submitted successfully",
                "next_steps": [
                    "Application submitted successfully",
                    "Verification will be done by local authorities",
                    "Card will be issued within 15 days"
                ]
            }

            
        except Exception as e:
            logger.error(f"❌ Ayushman Bharat form filling failed: {str(e)}")
            return {
                "success": False,
                "error_message": str(e)
            }

    async def _fill_netlify_demo_form(self, form_data: Dict[str, Any]) -> Dict[str, Any]:
        """Fill Netlify demo specific form"""
        try:
            logger.info("📝 Filling Netlify Demo form")
            
            # Since site is a SPA, wait a bit longer for js to load
            time.sleep(5)
            
            # Try to find and click a "Login" button if it exists first
            try:
                login_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Login') or contains(text(), 'Sign In')]")
                logger.info("Clicking potential Login button...")
                login_btn.click()
                time.sleep(2)
            except NoSuchElementException:
                logger.info("No login button found or needed on landing page.")

            fields_filled = 0
            
            # Map of field keys to possible selectors
            field_map = {
                "name": ["input[placeholder*='Name']", "input[name*='name']", "input[id*='name']"],
                "email": ["input[type='email']", "input[name*='email']", "input[placeholder*='Email']"],
                "problem": ["textarea", "input[placeholder*='Message']", "input[name*='message']", "input[id*='message']"]
            }

            for key, selectors in field_map.items():
                value = form_data.get(key) or form_data.get("additional_details", {}).get(key)
                # Fallback for problem/message from main 'problem' field or extracted data
                if key == "problem" and not value:
                     value = form_data.get("problem")
                
                if not value and key == "email":
                    value = "demo@example.com" # Default for demo
                    
                if value:
                    element = None
                    for selector in selectors:
                        try:
                            element = self.driver.find_element(By.CSS_SELECTOR, selector)
                            if element:
                                logger.info(f"Found {key} with selector: {selector}")
                                break
                        except NoSuchElementException:
                            continue
                    
                    if element:
                        try:
                            element.clear()
                            element.send_keys(str(value))
                            fields_filled += 1
                            logger.info(f"Filled {key}")
                        except Exception as e:
                             logger.warning(f"Failed to key into {key}: {e}")

            # Submit
            try:
                submit_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
                submit_btn.click()
                logger.info("Clicked submit button")
            except NoSuchElementException:
                # Try finding by text
                try: 
                    submit_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Submit') or contains(text(), 'Send')]")
                    submit_btn.click()
                    logger.info("Clicked submit button (by text)")
                except NoSuchElementException:
                    logger.warning("Could not find submit button")

            time.sleep(2)
            
            return {
                "success": True,
                "submission_id": f"NETLIFY_{int(time.time())}",
                "message": f"Netlify Demo form submitted. {fields_filled} fields filled.",
                "next_steps": [
                    "Check the website for the submitted entry",
                    "Verify if email confirmation was received"
                ]
            }
            
        except Exception as e:
            logger.error(f"❌ Netlify Demo form filling failed: {str(e)}")
            return {
                "success": False,
                "error_message": str(e)
            }
    
    async def _fill_generic_form(self, form_data: Dict[str, Any], fields: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Fill generic form based on field configuration"""
        try:
            logger.info("📝 Filling generic form")
            
            filled_fields = 0
            
            for field in fields:
                try:
                    field_value = form_data.get(field['id'])
                    if not field_value:
                        continue
                    
                    element = self.wait.until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, field['selector']))
                    )
                    
                    if field['type'] == 'text' or field['type'] == 'number':
                        element.clear()
                        element.send_keys(str(field_value))
                    elif field['type'] == 'select':
                        select = Select(element)
                        select.select_by_visible_text(str(field_value))
                    
                    filled_fields += 1
                    logger.info(f"✅ Filled field: {field['id']}")
                    
                except Exception as e:
                    logger.warning(f"⚠️ Could not fill field {field['id']}: {str(e)}")
            
            if filled_fields > 0:
                # Try to submit form
                submit_button = self.driver.find_element(By.CSS_SELECTOR, "input[type='submit'], button[type='submit']")
                submit_button.click()
                
                time.sleep(3)
                
                return {
                    "success": True,
                    "submission_id": f"GENERIC_{int(time.time())}",
                    "message": f"Form submitted successfully. {filled_fields} fields filled.",
                    "next_steps": ["Form submitted", "Check status later"]
                }
            else:
                return {
                    "success": False,
                    "error_message": "No fields could be filled"
                }
                
        except Exception as e:
            logger.error(f"❌ Generic form filling failed: {str(e)}")
            return {
                "success": False,
                "error_message": str(e)
            }
    
    async def _solve_captcha(self) -> bool:
        """Solve CAPTCHA using OCR"""
        try:
            logger.info("🔍 Looking for CAPTCHA...")
            
            # Look for common CAPTCHA selectors
            captcha_selectors = [
                "img[src*='captcha']",
                ".captcha img",
                "#captcha img",
                "img[alt*='captcha']"
            ]
            
            captcha_img = None
            for selector in captcha_selectors:
                try:
                    captcha_img = self.driver.find_element(By.CSS_SELECTOR, selector)
                    break
                except NoSuchElementException:
                    continue
            
            if not captcha_img:
                logger.info("ℹ️ No CAPTCHA found")
                return True
            
            logger.info("🎯 CAPTCHA found, attempting to solve...")
            
            # Take screenshot of CAPTCHA
            captcha_screenshot = captcha_img.screenshot_as_png
            
            # Save CAPTCHA image
            captcha_path = os.path.join(settings.TEMP_STORAGE_PATH, f"captcha_{int(time.time())}.png")
            with open(captcha_path, 'wb') as f:
                f.write(captcha_screenshot)
            
            # Use OCR to read CAPTCHA
            try:
                if not PYTESSERACT_AVAILABLE:
                    logger.warning("⚠️ pytesseract not installed/compatible. Cannot solve CAPTCHA.")
                    return False

                captcha_text = pytesseract.image_to_string(Image.open(captcha_path)).strip()
                logger.info(f"🔤 CAPTCHA text extracted: {captcha_text}")
                
                # Find CAPTCHA input field
                captcha_input = self.driver.find_element(By.CSS_SELECTOR, "input[name*='captcha'], input[id*='captcha']")
                captcha_input.clear()
                captcha_input.send_keys(captcha_text)
                
                # Clean up CAPTCHA image
                os.remove(captcha_path)
                
                logger.info("✅ CAPTCHA solved successfully")
                return True
                
            except Exception as ocr_error:
                logger.error(f"❌ OCR failed: {str(ocr_error)}")
                return False
                
        except Exception as e:
            logger.error(f"❌ CAPTCHA solving failed: {str(e)}")
            return False
    
    def _take_screenshot(self, name: str) -> Optional[str]:
        """Take screenshot for debugging"""
        try:
            if not self.driver:
                return None
            
            screenshot_path = os.path.join(
                settings.TEMP_STORAGE_PATH, 
                f"screenshot_{name}_{int(time.time())}.png"
            )
            
            self.driver.save_screenshot(screenshot_path)
            logger.info(f"📸 Screenshot saved: {screenshot_path}")
            
            return screenshot_path
            
        except Exception as e:
            logger.error(f"❌ Screenshot failed: {str(e)}")
            return None
    
    def _wait_for_element(self, selector: str, timeout: int = 10):
        """Wait for element to be present"""
        try:
            return WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, selector))
            )
        except TimeoutException:
            logger.warning(f"⏰ Element not found within {timeout}s: {selector}")
            return None