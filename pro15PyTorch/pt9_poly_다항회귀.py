"""
다항회귀: 데이터가 비선형 분포인 경우
선형 모델이 비선형 관계를 학습할 수 있도록 입력 feaure를 변환
"""
# 단순 선형회귀 모델
import os
os.environ['KMP_DUPLICATE_LIB_OK']='TRUE'
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import minmax_scale #	값을 0~1 범위로 정규화
from sklearn.metrics import r2_score #결정계수 (1에 가까울수록 설명력이 높음)

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset, random_split

np.random.seed(7)
torch.manual_seed(7)

# 가상의 feature, label 생성
x=np.linspace(-3,3,40).reshape(-1,1).astype(np.float32)
# linspace(start, stop, num=50):시작값과 끝값 사이를 균일한 간격으로 나누어 1차원 배열(또는 벡터)을 생성하는 함수
# np.arange: 간격(step)을 기준으로 값을 생성
# np.linspace: 개수(num)를 기준으로 구간을 나눔
print("가상의 결과값 x",x[:5])#[[-3.       ]
            #  [-2.8461537]
# y=x^2 + x +2 + noise
y=((x[:,0]**2)+x[:,0]+2+np.random.normal(0, 1.5, size=len(x))).astype(np.float32)
print("가상의 결과값 y",y[:5],'\n')
# plt.scatter(x,y)
# plt.show()

# tensor로 변환
x_tensor = torch.tensor(x,dtype=torch.float32)
y_tensor = torch.tensor(y.reshape(-1,1),dtype=torch.float32)
# print(x_tensor[:5])
# print(y_tensor[:5])

#r R2 Score 계산 함수 자성: 수식은 1-(SSR/SST)
def r2scoreFunc(y_true,y_pred):
    y_true=y_true.reshape(-1)
    y_pred=y_pred.reshape(-1)

    ss_res=np.sum((y_true - y_pred)**2)          # 잔차 제곱의 합
    ss_tot=np.sum((y_true - np.mean(y_true))**2) # 전체 제곱의 합
    return 1-(ss_res/ss_tot)

# 1. 선형회귀 모델
linear_model=nn.Linear(in_features=1, out_features=1)
criterion = nn.MSELoss()
linear_optimizer=optim.Adam(linear_model.parameters(),lr=0.01)

epochs=500

for epoch in range(epochs):
    y_pred=linear_model(x_tensor)
    loss=criterion(y_pred,y_tensor)
    linear_optimizer.zero_grad()
    loss.backward()
    linear_optimizer.step()

# 학습 데이터에 대한 예측
with torch.no_grad():
    y_pred_linear=linear_model(x_tensor).numpy()

# 2. 다항회귀 모델
# x_poly=[x,x^2] # feature를 확장
x_poly=np.column_stack([x[:,0], x[:,0]**2]).astype(np.float32)
print(x_poly[:3]) # 그냥 nd.array()타입

x_poly_tensor=torch.tensor(x_poly, dtype=torch.float32) #nd.array => tensor로

poly_model=nn.Linear(in_features=2, out_features=1) # 입력이 2개
poly_optimizer=optim.Adam(poly_model.parameters(),lr=0.01)

# 학습
for epoch in range(epochs):
    y_pred=poly_model(x_poly_tensor)
    loss=criterion(y_pred,y_tensor)
    poly_optimizer.zero_grad()
    loss.backward()
    poly_optimizer.step()

# 학습 데이터에 대한 예측
with torch.no_grad():
    y_pred_poly=linear_model(x_tensor).numpy()

# 그래프용 예측 데이터 만들기: 부드러운 x축 데이터
x_plot=np.linspace(x.min(),x.max(),300).reshape(-1,1).astype(np.float32)
x_plot_tensor=torch.tensor(x_plot,dtype=torch.float32)

# 선형회귀 모델의 그래프용 예측
with torch.no_grad():
    y_plot_linear=linear_model(x_plot_tensor).numpy()

# 다항 회귀 모델은 입력으로[x,x^2]형태가 필요함
x_plot_poly=np.column_stack([x_plot[:,0], x_plot[:,0]**2]).astype(np.float32)
x_plot_poly_tensor=torch.tensor(x_plot_poly,dtype=torch.float32)

# 다항 회귀 모델의 그래프용 예측
with torch.no_grad():
    y_plot_poly=poly_model(x_plot_poly_tensor).numpy()

# 모델 성능 계산
r2_linear=r2scoreFunc(y,y_pred_linear)
r2_poly=r2scoreFunc(y,y_pred_poly)
print('r2_linear r2 스코어 :',r2_linear)
print('r2_poly r2 스코어:',r2_poly)

# 시각화
plt.figure(figsize=(9,6))
plt.scatter(x,y,label="data")

plt.plot(x_plot,y_plot_linear,label=f'Linear Regressin(R²={r2_linear:.3f})') 
plt.plot(x_plot,y_plot_poly,label=f'Poly Regressin(R²={r2_poly:.3f})')
plt.xlabel('feature')
plt.ylabel('label')
plt.legend()
plt.grid(True)
plt.show()