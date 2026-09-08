import os
import sys
from playwright.sync_api import sync_playwright

def main():
    account = os.environ.get("ALWAYSDATA_ACCOUNT")  # 建议用邮箱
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

        # 更稳妥的定位方式（推荐用 label 或 placeholder）
        page.get_by_label("Email").fill(account)          # 或 page.locator('input[type="email"]').fill(...)
        page.get_by_label("Password").fill(password)      # 或 page.locator('input[type="password"]').fill(...)

        # 可选：勾选 “Stay logged in for 2 weeks”
        # page.get_by_label("Stay logged in for 2 weeks").check()

        print("提交登录...")
        page.get_by_role("button", name="Login").click()

        # 等待跳转或错误出现
        page.wait_for_load_state("networkidle", timeout=30000)

        # 更可靠的成功判断
        current_url = page.url
        if "login" not in current_url and ("admin.alwaysdata.com" in current_url):
            # 再确认一下页面上有没有退出/个人相关元素
            if page.locator("text=Logout").count() > 0 or page.locator("a[href*='logout']").count() > 0:
                print("✅ 登录成功！保活完成。")
            else:
                print(f"⚠️ URL 已变化但仍可能未完全登录，当前 URL: {current_url}")
                # 可以再截图或打印 title 辅助调试
                print(f"页面标题: {page.title()}")
                sys.exit(1)
        else:
            print(f"❌ 登录失败。当前 URL: {current_url}")
            # 可选：保存截图方便调试
            page.screenshot(path="login_fail.png")
            sys.exit(1)

        browser.close()

if __name__ == "__main__":
    main()
