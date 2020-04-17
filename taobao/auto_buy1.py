# !/usr/bin/env python
# -*- coding: utf-8 -*-

import time
from datetime import datetime, timedelta

from selenium.webdriver import Chrome, ChromeOptions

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

    now = datetime.now()
    print('login success:', now.strftime('%Y-%m-%d %H:%M:%S'))


'''
@:param times 抢购时间
@:param 结算方式 1-自动全选购物车结算 2-直接结算（需要手动勾选商品）
@:param order_price 下单金额
'''


def buy(times, choose, order_price):
    # 点击购物车里全选按钮
    if choose == 2:
        print("请手动勾选需要购买的商品")
    while True:
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')
        # 对比时间，时间到的话就点击结算
        if now > times:
            # 手动全选
            if choose == 1:
                while True:
                    try:
                        if browser.find_element_by_id("J_SelectAll1"):
                            browser.find_element_by_id("J_SelectAll1").click()
                            break
                    except:
                        print("找不到全选按钮")

            # 点击结算按钮
            try:
                settle_element = browser.find_element_by_id("J_Go")
                if settle_element:
                    settle_element.click()
                    print("结算成功，%s" % now)
            except:
                pass

            # 计数器，尝试5次后，不再尝试
            i = 0
            # 提交订单
            while True:
                try:
                    print('----before order element, time: %s' % datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f'))
                    order_element = browser.find_element_by_id('submitOrderPC_1').find_element_by_link_text('提交订单')
                    print('----after order element, time: %s' % datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f'))
                    if order_element:
                        price_element = browser.find_element_by_id('realPayPC_1').find_element_by_class_name(
                            'realpay--price')
                        price = float(price_element.text)
                        print("current price: %s, order price: %s, time: %s" % (
                            price, order_price, datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')))
                        # 如果价格小于指定金额，提交订单，否则休息10ms再提交
                        if price <= order_price:
                            order_element.click()
                            print("order success price: %s, time：%s" % (
                                price, datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')))
                        else:
                            print("refresh, time: %s" % datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f'))
                            # 如果刷新5次还没抢到，放弃再刷新，防止触发淘宝滑动条验证
                            if i >= 5:
                                break
                            browser.refresh()
                            i += 1
                            time.sleep(0.4)
                    else:
                        print("当前页面没有提交按钮, time: %s" % datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f'))
                except Exception as e:
                    print("try order exception, time: %s,  cause: %s" % (
                        datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f'), e))
            time.sleep(0.01)


if __name__ == "__main__":
    # 时间格式："2020-04-14 23:15:00.000000"
    times = input("请输入抢购时间，格式如(2020-04-15 14:00:00.000000):")
    # 如果不输入时间，默认为当前时间的下一个整点
    if not times:
        now = datetime.now()
        off_set = timedelta(hours=1)
        times = (now + off_set).strftime('%Y-%m-%d %H:00:00')
    # 防止网站检测出Selenium的window.navigator.webdriver属性，只需在启动Chromedriver之前，为Chrome开启实验性功能参数excludeSwitches，它的值为['enable-automation']
    options = ChromeOptions()
    options.add_experimental_option('excludeSwitches', ['enable-automation'])
    browser = Chrome(options=options)
    browser.maximize_window()
    login()
    choose = input("到时间自动勾选购物车请输入“1”，否则输入“2”：")
    order_price = float(input("指定下单金额："))
    print('times: %s, choose: %s, orderPrice: %s' % (times, choose, order_price))
    buy(times, choose, order_price)
