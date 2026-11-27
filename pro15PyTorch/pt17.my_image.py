# 손 글씨 이미지 읽기
import os
os.environ['KMP_DUPLICATE_LIB_OK']='True'

from PIL import Image
import numpy as np
import matplotlib.pyplot as plt
import torch

im=Image.open("number.png")

#이미지 크기 변경 및 흑백전환(반전)
#mnist dataset의 크기가 28*28

img=im.resize((28,28), Image.Resampling.LANCZOS).convert('L')
img_np=np.array(img)
print(img_np.shape) #(28 28)
print(img_np)

# 원본 이미지 시각화
plt.imshow(img_np,cmap='Greys')
plt.title('Original Image')
plt.show()

# ndarray -> tensor화
img_tensor=torch.tensor(img_np, dtype=torch.float32)
print(img_tensor.shape)
print(img_tensor)

# 분류모델은 정규화나 표준화를 하면 성능이 좋아짐
img_tensor=img_tensor/255.0
print(img_tensor)
# 결과에서 0인곳은 검은색 1에 가까우면 흰색 글씨

# 분류 모델에 넣을 때는 한줄로 나란히 배열을 해줘야 함 - flatten()
data=img_tensor.reshape(1,784)
print(data)
print(data.shape)


# 정규화 된 784열 이미지 텐서를 다시 28*28 형태로 변환 후 다시 시각화
plt.imshow(data.reshape(28,28),cmap='Greys')
plt.title('Normalized image')
plt.show() # 색상 이미지는 3채널을 사용함 RGB 하나씩

# 784줄을 한줄씩 구분하는 이유 -> 모델에 넣어주기 위해
# 정규화 하는 이유-> 더 나은 결과 얻기 위함
# 