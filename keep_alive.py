import os
import sys
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

def main():
    account = os.environ.get("ALWAYSDATA_ACCOUNT")
    password = os.environ.get("ALWAYSDATA_PASSWORD")

    if not account or not password:
        print("错误: 未配置 ALWAYSDATA_ACCOUNT 或 ALWAYSDATA_PASSWORD 环境变量！")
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

            # 更稳健的定位方式（兼容多种可能的 name / type）
            email_input = page.locator(
                'input[type="email"], input[name="login"], input[name="email"], input[name="auth-account"]'
            ).first
            password_input = page.locator('input[type="password"]').first

            email_input.wait_for(state="visible", timeout=20000)
            print("正在填写账号密码...")
            email_input.fill(account)
            password_input.fill(password)

            print("正在提交登录信息...")
            # 优先用按钮文字，其次用 type=submit
            login_btn = page.get_by_role("button", name="Login")
            if login_btn.count() == 0:
                login_btn = page.locator('button[type="submit"]')
            login_btn.click()

            page.wait_for_load_state("networkidle", timeout=30000)

            current_url = page.url
            print(f"当前 URL: {current_url}")

            # 判断是否登录成功
            if "login" not in current_url.lower():
                print("✅ 登录成功！Alwaysdata 控制台保活完成。")
            else:
                print("❌ 登录失败，请检查账号密码、是否开启 2FA 或出现验证码。")
                page.screenshot(path="login_fail.png", full_page=True)
                # 打印部分页面内容方便排查
                print("页面部分内容：")
                print(page.content()[:1500])
                sys.exit(1)

        except PlaywrightTimeoutError as e:
            print(f"❌ 超时错误: {e}")
            try:
                page.screenshot(path="login_fail.png", full_page=True)
            except Exception:
                pass
            sys.exit(1)
        except Exception as e:
            print(f"❌ 发生异常: {e}")
            try:
                page.screenshot(path="login_fail.png", full_page=True)
            except Exception:
                pass
            sys.exit(1)
        finally:
            browser.close()

if __name__ == "__main__":
    main()
