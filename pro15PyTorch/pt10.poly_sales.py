"""
다항회귀
"""
import os
os.environ['KMP_DUPLICATE_LIB_OK']='TRUE'

# 단순 선형회귀 모델
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import koreanize_matplotlib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset, random_split

from sklearn.datasets import load_diabetes
from torch.utils.tensorboard import SummaryWriter

# 재현성 설정
torch.manual_seed(7) # 파이토치의 값 고정
np.random.seed(7) # 넘파이 값 고정

# # 데이터 파일 작성 -csv
# # 광고비가 증가하면 매출도 증가하지만 언정도 이후에는 매출 증갑폭이 둔화되는 자료
# ad_cost=np.linspace(0,100,80) # 광고비 자료
# # sales = -0.06 * 광고비² + 7.5 * 광고비 + 40 + noise
# sales= -0.06 * (ad_cost **2) + 7.5 * ad_cost + 40 +\
#     np.random.normal(0,25,size=len(ad_cost))

# df=pd.DataFrame({'광고비':ad_cost, '매출':sales})
# print(df.head(3))
# df.to_csv('ad_sales.csv',index=False, encoding='utf-8-sig')

# 데이터 파일 읽기 - csv
df=pd.read_csv('ad_sales.csv')
print(df.head(3))
print(df.info())

# 결측치가 있다면 제거
df=df.dropna()
print(df.shape)

# feature,label 분리
x = df[['광고비']].values.astype(np.float32)
y = df[['매출']].values.astype(np.float32)

# 데이터 시각화
plt.figure(figsize=(8,5))
plt.scatter(x,y)
plt.xlabel('광고비')
plt.ylabel('매출')
plt.grid()
plt.show()


# train / split
indices=np.arange(len(x))
np.random.shuffle(indices)
x=x[indices]
y=y[indices]
train_size=int(len(x)*0.8)

x_train=x[:train_size]
x_test=x[:train_size]

y_train=y[:train_size]
y_test=y[:train_size]

print(x_train.shape, x_test.shape,y_train.shape, y_test.shape)

# Scaling(표준화): train 데이터 기준으로 평균과 표준편차 계산
x_mean=x_train.mean(axis=0)
x_std=x_train.std(axis=0)
x_train_scaled=(x_train-x_mean) / x_std
x_test_scaled=(x_test-x_mean) / x_std

y_mean=y_train.mean(axis=0)
y_std=y_train.std(axis=0)
y_train_scaled=(y_train-y_mean) / y_std
y_test_scaled=(y_test-y_mean) / y_std

# 다항 특성 생성 함수: degree=2이면 [x, x²]형태로 자료 생성
def make_ploy_features(x_scaled, degree=2):
    features=[x_scaled ** d for d in range(1, degree+1)]
    return np.concatenate(features, axis=1).astype(np.float32)

x_train_poly=make_ploy_features(x_train_scaled, degree=2) # 표준화 데이터를 다항특성으로 만들기
x_test_poly=make_ploy_features(x_test_scaled, degree=2) # 표준화 데이터를 다항특성으로 만들기
print("선형회귀 입력 자료 shape : ",x_train_scaled.shape) #(64, 1)
print("다항회귀 입력 자료 shape : ",x_train_poly.shape,'\n') #(64, 2)

# Tensor로 변환
x_train_scaled_tensor=torch.tensor(x_train_scaled, dtype=torch.float32)
x_test_scaled_tensor=torch.tensor(x_test_scaled, dtype=torch.float32)

x_train_poly_tensor=torch.tensor(x_train_poly, dtype=torch.float32)
x_test_poly_tensor=torch.tensor(x_test_poly, dtype=torch.float32)

y_train_scaled_tensor=torch.tensor(y_train_scaled, dtype=torch.float32)
y_test_scaled_tensor=torch.tensor(y_test_scaled, dtype=torch.float32)

# 평가함수: R2score, MSE, RMSE 직접 계산
def r2_score_npFunc(y_true,y_pred):
    ss_res=np.sum((y_true-y_pred)**2) # 잔차 제곱합_잔차: 실제값과 예측값의 차이
    ss_tot=np.sum(y_true-np.mean(y_true)**2) # 전체 제곱합_(전체-전체평균)²
    return 1-(ss_res/ss_tot) # 결정계수 r2_score

# 모델 평가 후 출력 함수
def evaluateModelFunc(name,y_true,y_pred):
    mse=np.mean((y_true-y_pred)**2)
    rmse=np.sqrt(mse)
    r2=r2_score_npFunc(y_true,y_pred)
    print(f'\n[{name}] MSE:{round(mse,3)}, RMSE{round(rmse,3)}, R2:{round(r2,3)}','\n')


# 모델 정의(선형회귀) feature 개수 1개
class LinearRegressionModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.linear=nn.Linear(1,1) # 1개 들어와서 1개 나감

        # 은닉층 없음. 그래서 Relu 뺌
        # 분류는 은닉층 많으면 효율 올라감
        # 리니어 방식은 은닉층 많아도 효율 별로 안오름

    def forward(self,x):
        return self.linear(x)


# 모델 정의(다항회귀) feature 개수 2개
class PolyRegressionModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.linear=nn.Linear(2,1) # 2개 들어와서 1개 나감

        # 은닉층 없음

    def forward(self,x):
        return self.linear(x)

linear_model=LinearRegressionModel()
poly_model=PolyRegressionModel()
print("선형모델: ",linear_model)
print("다항모델: ",poly_model,'\n')

# 모델 학습 함수
def train_modelFunc(model,x_train_t,y_train_t,epochs=2000,lr=0.01):
    criterion=nn.MSELoss()
    optimizer=optim.Adam(model.parameters(),lr=lr)
    loss_history=[]

    for epoch in range(epochs):
        model.train() # 학습모드로 변환. 안써도 되는데 가독성 좋게
        y_pred=model(x_train_t)
        loss=criterion(y_pred,y_train_t)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        loss_history.append(loss.item())

        if(epoch+1)%100==0:
            print(f'epoch:{epoch+1:5d}/{epochs}, loss:{loss.item():.5f}')
    return loss_history

# 모델 학습
print('\n 선형모델 학습')
linear_loss_history=train_modelFunc(linear_model,
x_train_scaled_tensor,y_train_scaled_tensor,epochs=2000,lr=0.01)

print('\n 다항모델 학습')
poly_loss_history=train_modelFunc(poly_model,
x_train_poly_tensor,y_train_scaled_tensor,epochs=2000,lr=0.01)


# 예측
linear_model.eval()
poly_model.eval()

with torch.no_grad():
    y_pred_linear_scaled_tensor=linear_model(x_test_scaled_tensor) # 예측값은 scaled y 기준
    y_pred_poly_scaled_tensor=poly_model(x_test_poly_tensor)

# Tensor -> ndArray
y_pred_linear_scaled=y_pred_linear_scaled_tensor.numpy()
y_pred_poly_scaled=y_pred_poly_scaled_tensor.numpy()

# 표준화 된 label을 원래 매출 단위로 복귀
y_pred_linear=y_pred_linear_scaled*y_std+y_mean
y_pred_poly=y_pred_poly_scaled*y_std+y_mean

# 두 모델 성능 비교
evaluateModelFunc("선형회귀", y_test, y_pred_linear)
evaluateModelFunc("다항회귀 degree=2", y_test, y_pred_poly)



#손실 시각화
plt.figure(figsize=(8,5))
plt.plot(linear_loss_history,label="선형회귀 손실")
plt.plot(poly_loss_history,label="다항회귀 손실")

plt.xlabel('학습횟수')
plt.ylabel('손실')
plt.legend()
plt.grid()
plt.show()

#####################################################
# 예측 회귀선 시각화
x_plot=np.linspace(x.min(),x.max(),300).reshape(-1,1).astype(np.float32)
x_plot_scaled=(x_plot-x_mean) / x_std
x_plot_poly=make_ploy_features(x_plot_scaled,degree=2)

x_plot_scaled_tensor=torch.tensor(x_plot_scaled,dtype=torch.float32)
x_plot_poly_tensor=torch.tensor(x_plot_poly,dtype=torch.float32)

linear_model.eval()
poly_model.eval()

with torch.no_grad():# 모델을 검증할 때는 결과만 봐야 하기 때문에 gradient(기울기)초기화 x
    y_plot_linear_scaled_tensor=linear_model(x_plot_scaled_tensor) # 예측값은 scaled y 기준
    y_plot_poly_scaled_tensor=poly_model(x_plot_poly_tensor)

# Tensor -> ndArray
y_plot_linear_scaled=y_plot_linear_scaled_tensor.numpy()
y_plot_poly_scaled=y_plot_poly_scaled_tensor.numpy()

# 표준화 된 label을 원래 매출 단위로 복귀
y_plot_linear=y_plot_linear_scaled*y_std+y_mean
y_plot_poly=y_plot_poly_scaled*y_std+y_mean

##예측회귀선 손실 시각화
plt.figure(figsize=(8,5))
plt.scatter(x_train,y_train,alpha=0.5, label='train data')
plt.scatter(x_test,y_test,alpha=0.8, label='test data')

plt.plot(x_plot,y_plot_linear,label="선형회귀 손실")
plt.plot(x_plot,y_plot_poly,label="다항회귀 손실")

plt.xlabel('광고비')
plt.ylabel('판매량')
plt.legend()
plt.grid()
plt.show()