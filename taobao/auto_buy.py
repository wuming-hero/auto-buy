# !/usr/bin/env python
# -*- coding: utf-8 -*-

import time
from datetime import datetime, timedelta

from selenium.webdriver import Chrome, ChromeOptions, DesiredCapabilities
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

'''
淘宝秒杀脚本，扫码登录版

5 start 
项目地址： https://github.com/LLion5/TB_QiangGou
'''


def login():
    # 打开淘宝登录页，并进行扫码登录
    browser.get("https://www.taobao.com")
    time.sleep(3)
    if browser.find_element_by_link_text("亲，请登录"):
        browser.find_element_by_link_text("亲，请登录").click()
        print("请在15秒内完成扫码")
        time.sleep(15)
        browser.get("https://cart.taobao.com/cart.htm")
    time.sleep(3)
    print('login success:', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))


'''
@:param times 抢购时间
@:param 结算方式 1-自动全选购物车结算 2-直接结算（需要手动勾选商品）
@:param order_price 下单金额
'''


def buy(buy_time_str, order_price):
    # 时间到则直接抢购计数器，尝试5次后，不再尝试
    i = 0
    while True:
        # 当前时间
        now = datetime.now()
        # 抢购时间
        buy_time = datetime.strptime(buy_time_str, '%Y-%m-%d %H:%M:%S')
        seconds = (buy_time - now).total_seconds()
        # 休息整秒，可以在还有0.xx秒时进行刷新
        int_seconds = int(seconds)
        print('now: %s, seconds: %s, int second: %s' % (now, seconds, int_seconds))
        # 如果当前还没到抢购时间，小憩会儿（小憩时间为他们之间的整数秒）
        if int_seconds > 0:
            time.sleep(int_seconds)
            continue
        if seconds > 0:
            print('now: %s, seconds: %s' % (now, seconds))
            continue
        # 到时间后，尝试下单
        print('---->>>>ready order, time: %s<<<<----' % datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f'))
        try:
            if i == 0:
                # 第一次，刷新下再提交
                browser.refresh()
            print('----before order element, time: %s' % datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f'))
            # order_ele = browser.find_element_by_id('submitOrderPC_1').find_element_by_link_text('提交订单')
            # price_ele = browser.find_element_by_id('realPayPC_1').find_element_by_class_name('realpay--price')
            # 找到提交订单按钮，则判断是否要提交订单，10秒内，每隔10ms尝试找提交订单和当前价格
            order_ele = WebDriverWait(browser, 10).until(EC.presence_of_element_located(
                (By.XPATH, '//div[@id="submitOrderPC_1"]//a[@class="go-btn"]')), 10)
            print('----after order element, time: %s' % datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f'))
            price_ele = WebDriverWait(browser, 10).until(EC.presence_of_element_located(
                (By.XPATH, '//div[@id="realPayPC_1"]//span[@class="realpay--price"]')), 10)
            print('----after price element, time: %s' % datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f'))
            # TODO 此处，两个dome都找到再做处理，尽量减少dom exception
            if order_ele and price_ele:
                price = float(price_ele.text)
                print("current price: %s, order price: %s, time: %s" % (
                    price, order_price, datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')))
                # 如果价格小于指定金额，提交订单，否则休息10ms再提交
                if price <= order_price:
                    try:
                        order_ele.click()
                        print("order success price: %s, time：%s" % (
                            price, datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')))
                    except Exception as e:
                        browser.find_element_by_id('submitOrderPC_1').find_element_by_link_text('提交订单').click()
                        print("order success2 price: %s, time：%s" % (
                            price, datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')))
                    # 下单成功就直接停掉，否则事件还没提交，又被刷新了，造成下单失败
                    break
                else:
                    # 如果刷新5次还没抢到，放弃再刷新，防止触发淘宝滑动条验证
                    if i >= 3:
                        break
                    browser.refresh()
                    i += 1
                    print("refresh times: %s, time: %s" % (i, datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')))
            else:
                print("当前页面没有提交按钮, time: %s" % datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f'))
        except Exception as e:
            print("try order exception, time: %s,  cause: %s" % (datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f'), e))


'''
主入口
1. 初始化浏览器
2. 登录
'''
if __name__ == "__main__":
    # 时间格式："2020-04-14 23:15:00.000000"
    buy_time_str = input("请输入抢购时间，格式如(2020-04-15 14:00:00.000000):")
    # 如果不输入时间，默认为当前时间的下一个整点
    if not buy_time_str:
        now = datetime.now()
        off_set = timedelta(hours=1)
        buy_time_str = (now + off_set).strftime('%Y-%m-%d %H:00:00')
    # 防止网站检测出Selenium的window.navigator.webdriver属性，设置为开发者模式，防止被各大网站识别出来使用了Selenium
    options = ChromeOptions()
    options.add_experimental_option('excludeSwitches', ['enable-automation'])
    # 修改页面加载策略，注释这两行会导致最后输出结果的延迟，即等待页面加载完成再输出
    desired_capabilities = DesiredCapabilities.CHROME
    desired_capabilities["pageLoadStrategy"] = "none"
    # 不加载图片，提高效率 1-加载 2-不加载 3-不加载外网图片
    prefs = {"profile.managed_default_content_settings.images": 2}
    options.add_experimental_option("prefs", prefs)
    browser = Chrome(options=options, desired_capabilities=desired_capabilities)
    browser.maximize_window()
    login()
    order_price = float(input("指定下单金额："))
    print('buy time: %s, orderPrice: %s' % (buy_time_str, order_price))
    buy(buy_time_str, order_price)
