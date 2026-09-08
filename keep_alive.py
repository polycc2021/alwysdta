import os
import sys
import requests
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

def send_telegram(message: str):
    """发送 Telegram 通知"""
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        print("⚠️ 未配置 TELEGRAM_BOT_TOKEN 或 TELEGRAM_CHAT_ID，跳过通知")
        return

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }

    try:
        resp = requests.post(url, json=payload, timeout=15)
        if resp.status_code == 200:
            print("✅ Telegram 通知已发送")
        else:
            print(f"⚠️ Telegram 通知发送失败: {resp.status_code} - {resp.text}")
    except Exception as e:
        print(f"⚠️ 发送 Telegram 通知时出错: {e}")


def main():
    account = os.environ.get("ALWAYSDATA_ACCOUNT")
    password = os.environ.get("ALWAYSDATA_PASSWORD")

    if not account or not password:
        msg = "❌ 错误: 未配置 ALWAYSDATA_ACCOUNT 或 ALWAYSDATA_PASSWORD 环境变量！"
        print(msg)
        send_telegram(msg)
        sys.exit(1)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            locale="en-US",
        )
        page = context.new_page()

        try:
            print("开始访问 Alwaysdata 登录页面...")
            page.goto("https://admin.alwaysdata.com/login/", timeout=60000)
            page.wait_for_load_state("networkidle")

            # 更稳健的定位方式
            email_input = page.locator(
                'input[type="email"], input[name="login"], input[name="email"], input[name="auth-account"]'
            ).first
            password_input = page.locator('input[type="password"]').first

            email_input.wait_for(state="visible", timeout=20000)
            print("正在填写账号密码...")
            email_input.fill(account)
            password_input.fill(password)

            print("正在提交登录信息...")
            login_btn = page.get_by_role("button", name="Login")
            if login_btn.count() == 0:
                login_btn = page.locator('button[type="submit"]')
            login_btn.click()

            page.wait_for_load_state("networkidle", timeout=30000)

            current_url = page.url
            print(f"当前 URL: {current_url}")

            if "login" not in current_url.lower():
                success_msg = (
                    "✅ <b>Alwaysdata 保活成功</b>\n\n"
                    f"账号: <code>{account}</code>\n"
                    f"当前 URL: {current_url}\n"
                    "登录管理后台成功，保活完成。"
                )
                print("✅ 登录成功！Alwaysdata 控制台保活完成。")
                send_telegram(success_msg)
            else:
                fail_msg = (
                    "❌ <b>Alwaysdata 保活失败</b>\n\n"
                    f"账号: <code>{account}</code>\n"
                    f"当前 URL: {current_url}\n"
                    "可能原因：密码错误、开启了 2FA、出现验证码等。"
                )
                print("❌ 登录失败，请检查账号密码、是否开启 2FA 或出现验证码。")
                page.screenshot(path="login_fail.png", full_page=True)
                print("页面部分内容：")
                print(page.content()[:1500])
                send_telegram(fail_msg)
                sys.exit(1)

        except PlaywrightTimeoutError as e:
            error_msg = f"❌ Alwaysdata 保活超时\n\n错误信息: {str(e)}"
            print(f"❌ 超时错误: {e}")
            try:
                page.screenshot(path="login_fail.png", full_page=True)
            except Exception:
                pass
            send_telegram(error_msg)
            sys.exit(1)
        except Exception as e:
            error_msg = f"❌ Alwaysdata 保活发生异常\n\n错误信息: {str(e)}"
            print(f"❌ 发生异常: {e}")
            try:
                page.screenshot(path="login_fail.png", full_page=True)
            except Exception:
                pass
            send_telegram(error_msg)
            sys.exit(1)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
