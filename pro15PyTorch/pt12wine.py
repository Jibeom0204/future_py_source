"""
와인의 등급
"""
import os
os.environ['KMP_DUPLICATE_LIB_OK']='TRUE'

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import koreanize_matplotlib
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler 

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset, random_split

np.random.seed(42)
torch.manual_seed(42)

# 데이터 읽기
wine_data_frame=pd.read_csv("https://raw.githubusercontent.com/pykwon/python/refs/heads/master/testdata_utf8/wine.csv",header=None)
print(wine_data_frame.head(2))
print(wine_data_frame.info()) # 마지막 열이 label(clsass)
print(wine_data_frame.iloc[:,12].unique()) # 1 레드 0 화이트
print(len(wine_data_frame[wine_data_frame.iloc[:,12]==0]))#4898
print(len(wine_data_frame[wine_data_frame.iloc[:,12]==1]))#1599 클래스 불균형

# feature/label 분리
dataset=wine_data_frame.values
x=dataset[:, 0:12].astype(np.float32)
y=dataset[:, -1].astype(np.float32)
print(x[:2])
print(y[:2])

###############################################################################

# train / test split
x_train,x_test, y_train, y_test=train_test_split(
    x,y,test_size=0.3,stratify=y,shuffle=True,random_state=12
)
print(f'x 훈련:{x_train.shape}, x 테스트: {x_test.shape}, y 훈련: {y_train.shape}, y 테스트: {y_test.shape}')
# x 훈련:(4547, 12). feature는 12개

# 스케일링(표준화)
scaler=StandardScaler()
# 각 특성의 평균을 0, 분산과 표준편차를 1로 맞춰
# 머신러닝 모델이 단위가 다른 피처들을 균형 있게 학습하도록 돕기 위해 사용
x_train_scaled=scaler.fit_transform(x_train).astype(np.float32)
x_test_scaled=scaler.fit_transform(x_test).astype(np.float32)

# train data를 train / validation으로 분리
x_train_part, x_val, y_train_part, y_val=train_test_split(
    x_train_scaled,y_train,test_size=0.2,stratify=y_train,random_state=12
)#stratify=y_train??
print("학습 데이터 안의 학습 데이터: ",x_train_part.shape,y_train_part.shape)
print("학습 데이터 안의 검증 데이터: ",x_val.shape, y_val.shape)
print("테스트 데이터 : ",x_test_scaled.shape, y_test.shape,'\n\n')#(910, 12) (910,)
###############################################################################

# ndArray => Tensor
x_train_tensor=torch.tensor(x_train_part, dtype=torch.float32)
y_train_tensor=torch.tensor(y_train_part.reshape(-1,1), dtype=torch.float32)
# y_train_tensor=torch.tensor(y_train_part, dtype=torch.float32).view(-1,1) # 상동.view()는 PyTorch의 명령어
# # 데이터의 결과가 (910, 12) (910,) 이래서 차원을 맞춰 줘야함. y에 차원 작업해주기

x_val_tensor=torch.tensor(x_val, dtype=torch.float32)
y_val_tensor=torch.tensor(y_val.reshape(-1,1), dtype=torch.float32)

x_test_tensor=torch.tensor(x_test_scaled, dtype=torch.float32)
y_test_tensor=torch.tensor(y_test.reshape(-1,1), dtype=torch.float32)


# 미니배치 처리를 위해 DataLoader를 생성
train_dataset=TensorDataset(x_train_tensor,y_train_tensor) # pd.Dataframe처럼 Tensor형태로 데이터셋을 만듬
train_loader=DataLoader(train_dataset,batch_size=64,shuffle=True)# 만들어진 셋을 바탕으로 64개 단위로 모델에 넘겨주는 DataLoader

# 모델 정의
class WineClassifier(nn.Module):
    def __init__(self):
        super().__init__()
        
        self.net=nn.Sequential( # 구조와 흐름을 같이 생성
            nn.Linear(12,32),
            nn.ReLU(),

            nn.Linear(32,24),
            nn.ReLU(),
            
            nn.Linear(24,8),
            nn.ReLU(),

            nn.Linear(8,1)
            # nn.Sigmoid() # 왜 멈췄냐(주석 변경)?
            # 손실함수BCEWithLogitsLoss() 얘를 쓰는 경우 ㄴSigmoid 안써도 `됨
        )

    def forward(self,x):
        return self.net(x)

device=torch.device("cuda" if torch.cuda.is_available() else "cpu") # 사용장치. cuda GPU 안되면 내장 CPU사용
print("사용하는 장치 : ", device)
model=WineClassifier().to(device=device)

print("모델 결과",model)

# criterion=nn.BCELoss(
# 
#- > 이거 쓰려면  Sigmoid() 사용해야함
criterion=nn.BCEWithLogitsLoss() #=> 내부적으로 Sigmoid() + Binary cross Entropy를 한꺼번에 처리
optimizer=optim.Adam(model.parameters(),lr=0.001) #lr 안줘도 기본값이 0.01

def evaluate_modelFunc(model,x_data,y_data):
    model.eval()
    x_data= x_data.to(device)
    y_data= y_data.to(device)

    with torch.no_grad():
        logits=model(x_data) #pred
        loss=criterion(logits,y_data).item()

        # logit -> sigmoid(확룰) - > 0~1
        prob=torch.sigmoid(logits)
        pred=(prob>=0.5).float()
        acc=(pred==y_data).float().mean().item()
    return loss,acc

# 참고로 훈련되지 않은 모델의 정확도를 먼저 확인
train_loss_before, train_acc_before=evaluate_modelFunc(
    model,x_train_tensor,y_train_tensor
)
print(f'훈련되지 않은 모델의 정확도: {train_acc_before * 100:2f}%') #75.391


# 조기 종료+최적 모델 저장 준비
patience=5
best_val_loss=np.inf
patience_count=0 # 개선되지 않은 것 카운트

MODEL_DIR = './winemodel'
if not os.path.exists(MODEL_DIR):
    os.makedirs(MODEL_DIR)

modelpath='./winemodel/winemodel_torch.pth'


# 모델 학습
EPOCHS=5000
history={
    'loss':[], 'accuracy':[], 'val_loss':[], 'val_accuracy':[]
}

for epoch in range(EPOCHS):
    model.train()
    train_loss_sum=0
    train_correct=0
    train_total=0
    

    for batch_x,batch_y in train_loader:
        batch_x=batch_x.to(device)
        batch_y=batch_y.to(device)

        logits=model(batch_x) # 예측값 계산
        loss = criterion(logits,batch_y)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        train_loss_sum+=loss.item() * batch_x.size(0)

        prob=torch.sigmoid(logits) #accuracy 계산
        pred=(prob >= 0.5).float()

        train_correct += (pred==batch_y).sum().item()
        train_total += batch_y.size(0)
    # epoch 단위 train loss / accuracy 계산
    train_loss = train_loss_sum / train_total
    train_acc=train_correct/train_total

    #valid 평가
    val_loss,val_acc = evaluate_modelFunc(model,x_val_tensor,y_val_tensor)

    history['loss'].append(train_loss)
    history['accuracy'].append(train_acc)
    history['val_loss'].append(val_loss)
    history['val_accuracy'].append(val_acc)

    print(
        f'Epoch [{epoch+1}/{EPOCHS}]'
        f'loss {train_loss:.4f} '
        f'accuracy {train_acc:.4f} '
        f'val_loss {val_loss:.4f} '
        f'val_accuracy {train_acc:.4f} '
        )

    # 최고의 모델 저장
    if val_loss < best_val_loss: # 검증 손실이 개선된 경우
        best_val_loss=val_loss
        patience_count=0

        # 최적의 모델의 파라미터
        torch.save(model.state_dict(),modelpath)
        print(f'최적 모델 저장 : {epoch+1}, val_loss:{best_val_loss:.5f}')
    else:
        patience_count += 1

    # 조기 종료: patience 횟수 만큼 val_loss가 개선되지 않으면 조기 종료
    if patience_count >=patience:
        print(f'조기 종료 발생 : {epoch+1}번에서 학습 중단')
        break


print('\n\n========학습종료===========')
print("전체 학습 횟수: ",len(history['loss']))
print('최적 학습 횟수: ', np.argmin(history['loss'])+1)
print('최소 검증 손실: ',best_val_loss)

print('\n========저장된 최적의 모델 읽기===========')
best_model=WineClassifier().to(device=device)
best_model.load_state_dict(torch.load(modelpath,map_location=device))

best_model.eval()

# test data로 평가
test_loss, test_acc=evaluate_modelFunc(best_model,x_test_tensor,y_test_tensor)
print(f'훈련되지 않은 모델의 정확도: {train_acc_before * 100:2f}')
print(f'test 손실(loss) : {test_loss:.4f}')

# 시각화 - loss
epoch_len=np.arange(len(history['loss']))

plt.figure(figsize=(8,5))
plt.plot(epoch_len,history['val_loss'],c='red', label='val_loss')
plt.plot(epoch_len,history['loss'],c='blue', label='val_loss')
plt.xlabel('epochs')
plt.ylabel('loss')
plt.legend()
plt.grid()
plt.show()

# 시각화 - accuracy
plt.figure(figsize=(8,5))
plt.plot(epoch_len,history['val_accuracy'],c='red', label='val_accuracy')
plt.plot(epoch_len,history['accuracy'],c='blue', label='accuracy')
plt.xlabel('epochs')
plt.ylabel('accuracy')
plt.legend()
plt.grid()
plt.show()

# 저장된 모델로 예측
new_data=x_test[:5,:]
print('원본 데이터: ',new_data)

# 스케일링 => tensor화
new_data_scale=scaler.fit_transform(new_data).astype(np.float32)
new_data_tensor=torch.tensor(new_data_scale, dtype=torch.float32).to(device)

with torch.no_grad():
    logits=best_model(new_data_tensor)
    new_prob=torch.sigmoid(logits) # logits를 확률로 변환(0~1의 실수)
    new_pred=(new_prob>=0.5).int()

print('예측 확률 : ', new_prob.cpu().numpy().ravel())
print('예측 결과 : ', new_pred.cpu().numpy().ravel())
print('실제 정답 : ', y_test[:5].astype(int))
