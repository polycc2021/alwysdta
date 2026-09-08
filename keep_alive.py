import os
import sys
from playwright.sync_api import sync_playwright

def main():
    account = os.environ.get("ALWAYSDATA_ACCOUNT")
    password = os.environ.get("ALWAYSDATA_PASSWORD")

    if not account or not password:
        print("错误: 未配置 ALWAYSDATA_ACCOUNT 或 ALWAYSDATA_PASSWORD 环境变量！")
        sys.exit(1)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        print("开始访问 Alwaysdata 登录页面...")
        page.goto("https://admin.alwaysdata.com/login/", timeout=60000)

        # 填入账号与密码
        page.fill('input[name="auth-account"]', account)
        page.fill('input[name="auth-password"]', password)

        # 点击登录按钮
        print("正在提交登录信息...")
        page.click('button[type="submit"]')

        # 等待页面加载完成
        page.wait_for_load_state("networkidle")

        # 判断是否登录成功 (检测 URL 改变或退出按钮是否存在)
        if "login" not in page.url:
            print("✅ 登录成功！Alwaysdata 控制台保活完成。")
        else:
            print(f"❌ 登录失败，请检查账号密码或验证码拦截。当前 URL: {page.url}")
            sys.exit(1)

        browser.close()

if __name__ == "__main__":
    main()