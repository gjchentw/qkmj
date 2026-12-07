#!/usr/bin/env python3
"""把 legacy/QKMJ/gb/mjgps.c（0.95 版伺服器的原始碼，簡體字、GB 編碼）轉成 Big5。

repo 裡 0.95 版的伺服器只有這一份原始碼，而它是給簡體中文使用者的版本：程式與繁體版相同，
只有送給用戶端的四十幾句大廳訊息是簡體字。0.95p5 的用戶端用 Big5 顯示，直接拿來用的話這些
訊息會變成亂碼。這支程式把用到的 32 個簡體字換成對應的繁體字再轉成 Big5；遇到對照表裡沒有、
Big5 也沒有的字就停下來，不會自己猜。

用法：gb2big5.py <輸入檔> <輸出檔>
"""
import sys

# 只列這個檔案實際用到、而且 Big5 沒有的字
S2T = dict(zip('个为内册吗对将数时来没满称线经给统证请败过运这进连长问闲间题额验',
               '個為內冊嗎對將數時來沒滿稱線經給統證請敗過運這進連長問閒間題額驗'))


def main():
    source, target = sys.argv[1:3]
    text = open(source, 'rb').read().decode('gb18030')
    text = ''.join(S2T.get(ch, ch) for ch in text)
    try:
        data = text.encode('big5')
    except UnicodeEncodeError as error:
        sys.exit('gb2big5.py：「%s」不在對照表裡，Big5 也沒有這個字' % text[error.start:error.end])
    open(target, 'wb').write(data)


if __name__ == '__main__':
    main()
