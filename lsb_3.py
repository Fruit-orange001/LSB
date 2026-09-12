from skimage import io
from PIL import Image
import numpy as np
import matplotlib.pyplot as plt

image = io.imread('./鼠鼠表情包.png')
plt.imshow(image)
plt.show()

secret = io.imread('./二维码.png')
plt.imshow(secret,cmap='gray')
plt.show()

secret = secret[:,:]
secret[secret>0] = 1
print(image.shape)#打印表层图片的像素信息
print(secret.shape)#打印隐写的图片
print(np.unique(secret))

# #发现图片不匹配 调整图片
# if secret.shape != image.shape[0:2]:
#     secret_resized = secret.resize((1768,1666),Image.LANCZOS)
# secret  = np.array(secret_resized)
# print(secret)
    
image_red = image[:,:,0] #将数据隐写在红色通道的信息中
# image_red = image_red & 0xFE

ones = np.ones_like(image_red)
mask = ~ones
remove_last_bit = image_red & mask
# for z in remove_last_bit[:,:].flatten():
#     print(bin(x))
encoded = remove_last_bit | secret
target = image.copy()
target[:,:,0] = encoded
plt.imshow(target)
plt.show()
red = target[:,:,0]
ones = np.ones_like(image_red)
secret = red & ones
plt.imshow(secret,cmap='gray')
plt.show()
