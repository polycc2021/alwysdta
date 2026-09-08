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
        # 伪装为真实桌面浏览器环境，规避基础反爬检测
        browser = p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-blink-features=AutomationControlled",
            ]
        )
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 800}
        )
        page = context.new_page()

        print("开始访问 Alwaysdata 登录页面...")
        try:
            response = page.goto("https://admin.alwaysdata.com/login/", timeout=60000)
            page.wait_for_load_state("domcontentloaded")
            print(f"页面加载完成，状态码: {response.status}，当前标题: '{page.title()}'")
        except Exception as e:
            print(f"访问页面超时或出错: {e}")
            sys.exit(1)

        # 检查是否命中人机验证或拦截页
        if "Just a moment..." in page.title() or "Cloudflare" in page.title():
            print("❌ 触发了 Cloudflare 人机验证，GitHub Actions IP 被拦截！")
            sys.exit(1)

        # 通用兼容选择器匹配账号框
        account_selector = 'input[name="auth-account"], input[name="account"], #id_account, input[type="text"]'
        password_selector = 'input[name="auth-password"], input[name="password"], #id_password, input[type="password"]'

        try:
            print("等待登录输入框加载...")
            page.wait_for_selector(account_selector, timeout=15000)
            
            # 填入账号与密码
            page.fill(account_selector, account)
            page.fill(password_selector, password)

            print("正在提交登录信息...")
            page.click('button[type="submit"], input[type="submit"]')

            # 等待跳转
            page.wait_for_load_state("networkidle")

            if "login" not in page.url:
                print("✅ 登录成功！Alwaysdata 控制台保活完成。")
            else:
                print(f"❌ 登录失败，请检查账号密码。当前 URL: {page.url}")
                sys.exit(1)

        except Exception as e:
            print(f"定位或填充元素失败: {e}")
            # 输出当前页面 HTML 方便排查
            print("当前页面内容片段:")
            print(page.content()[:500])
            sys.exit(1)

        finally:
            browser.close()

if __name__ == "__main__":
    main()
