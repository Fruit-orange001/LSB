from PIL import Image

image = (Image.open('F:\数据隐写\二维码.png'))
pixel = image.load()

#设置隐写信息 secret 转为ASCII码 再转为二进制(ASCII 0 -127)
secret = "HELLO"

secretAscii = ""

#打印 补8位后的ASCII码的二进制数

for  i in secret:
    # print(bin(ord(i))[2:].rjust(8,'0'))
    secretAscii += bin(ord(i))[2:].rjust(8,'0')
    # print(f"生成的二进制码{secretAscii}")
    # print(secretAscii)

#获得准备的图片像素信息
#print(image.size)
width,height = image.size
index = 0
end = len(secretAscii)
for x in range(width):
    for y in range(height):
        # print(x,y,'--->',pixel[x,y])
        R,G,B = pixel[x,y]
        if index < end:
            R = (R & 0xFE) | int(secretAscii[index])
            pixel[x,y] = (R,G,B)
            index += 1
        if index < end:
            G = (G & 0xFE) | int(secretAscii[index])
            pixel[x,y] = (R,G,B)
            index += 1
        if index < end:
            B = (B & 0xFE) | int(secretAscii[index])
            pixel[x,y] = (R,G,B)
            index += 1

image.save('隐写后的图片.png')