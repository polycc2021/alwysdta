import os
import sys
from playwright.sync_api import sync_playwright

def main():
    account = os.environ.get("ALWAYSDATA_ACCOUNT")
    password = os.environ.get("ALWAYSDATA_PASSWORD")

    if not account or not password:
        print("错误: 未配置 ALWAYSDATA_ACCOUNT 或 ALWAYSDATA_PASSWORD")
        sys.exit(1)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        print("访问登录页...")
        page.goto("https://admin.alwaysdata.com/login/", timeout=60000)
        page.wait_for_load_state("networkidle")

        # 更可靠的定位方式
        email_input = page.locator('input[type="email"], input[name="login"], input[name="email"]').first
        password_input = page.locator('input[type="password"]').first

        email_input.wait_for(state="visible", timeout=15000)
        email_input.fill(account)
        password_input.fill(password)

        print("提交登录...")
        # 点击 Login 按钮
        page.get_by_role("button", name="Login").click()
        # 或者 page.locator('button[type="submit"]').click()

        page.wait_for_load_state("networkidle", timeout=30000)

        current_url = page.url
        print(f"当前 URL: {current_url}")

        if "login" not in current_url:
            print("✅ 登录成功！Alwaysdata 控制台保活完成。")
        else:
            print("❌ 登录失败，请检查账号密码或是否有验证码/2FA。")
            page.screenshot(path="login_fail.png")
            # 打印页面部分内容方便调试
            print(page.content()[:2000])
            sys.exit(1)

        browser.close()

if __name__ == "__main__":
    main()
