# !/usr/bin/env python
# -*- coding: utf-8 -*-

import datetime
import time

from selenium import webdriver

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

    now = datetime.datetime.now()
    print('login success:', now.strftime('%Y-%m-%d %H:%M:%S'))


def buy(times, choose, order_price):
    # 点击购物车里全选按钮
    if choose == 2:
        print("请手动勾选需要购买的商品")
    while True:
        now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')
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
                    print("结算成功")
                    # 点结算，可能没那么快进入提交订单页面，稍微小憩下再提交订单
                    time.sleep(0.1)
            except:
                pass

            # 计数器，尝试5次后，不再尝试
            i = 0
            # 提交订单
            while True:
                try:
                    order_element = browser.find_element_by_link_text('提交订单')
                    if order_element:
                        price_element = browser.find_element_by_class_name('realpay--price')
                        now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')
                        price = float(price_element.text)
                        print("current price: %s, order price: %s, time: %s" % (price, order_price, now))
                        # 如果价格小于指定金额，提交订单，否则休息10ms再提交
                        if price <= order_price:
                            order_element.click()
                            print("order success price: %s, time：%s" % (price, now))
                        else:
                            print("refresh, price: %s, order price: %s, time: %s" % (price, order_price, now))
                            browser.refresh()
                            time.sleep(0.5)
                    else:
                        print("当前页面没有提交按钮")
                except Exception as e:
                    print("再次尝试提交订单, %s" % e)
            time.sleep(0.01)


if __name__ == "__main__":
    times = input("请输入抢购时间，格式如(2020-04-14 23:15:00.000000):")
    # 时间格式："2020-04-14 23:15:00.000000"
    browser = webdriver.Chrome()
    browser.maximize_window()
    login()
    choose = input("到时间自动勾选购物车请输入“1”，否则输入“2”：")
    order_price = float(input("指定下单金额："))
    buy(times, choose, order_price)
