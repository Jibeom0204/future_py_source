"""
pytorch: 파이썬 기반의 오픈 소스 딥러닝 및 머신러닝 프레임워크

핵심특징
1. 동적 계산 그래프: 코드 실행 시점에 계산 그래프를 생성
디버깅과 모델 구조 실험의 직관성
2. 텐서 및 자동 미분: GPU 가속기 연산을 지원하는 다차원 텐서와
역전파를 위한 자동 미분 제공
3. 성능최적화 및 분산 학습: torch.compile을 통한 컴파일 최적화와 torch.distributed 기반의 대규모 분산학습 지원
4. 하드웨오 호환성: CUDA(NVIDIA GPU), ROCm, MPS 등 다양한 가속 환경 지원
"""
# 모듈 설치
# pip install torch torchvision torchaudio
# pip install tensorflow

#Tensor -> Numpy 차이: 형변환 -> Tensor 값 변경 ->in-place 연산 -> 난수 흐름

import torch
import numpy as np

print(torch.__version__) # 2.14.1+cpu
print('GPU 사용가능 여부: ', torch.cuda.is_available())
print("GPU 장치 정보: ", torch.cuda.get_device_name(0) 
      if torch.cuda.is_available()
      else()
      )
# PyTorch는 기본적으로 Eager Execution(즉시 실행) 방식으로 동작

print('\nTensor: PyTorch에서 데이터를 담는 기본 자료 구조(숫자 데이터 저장용 다차원 배열)')
# ndarray와 유사하나 PyTorch 연산에 사용되도록 만들어진 객체(딥러닝 연산, GPU연산, 자동미분)
print(12,type(12)) # 12 <class 'int'> 파이썬 상수. 파이썬이 직접 연산하는거
print(torch.tensor(12),type(torch.tensor(12))) # tensor(12) <class 'torch.Tensor'>. 0d(0차원)텐서 = 스칼라(scalar)
print(torch.tensor([12]),type(torch.tensor([12]))) # tensor([12]) <class 'torch.Tensor'>.  1차원 텐서=벡터(vector)
print(torch.tensor([[12]]),type(torch.tensor([[12]]))) # tensor([[12]]) <class 'torch.Tensor'>. 2차원텐서=행렬(matrix)
print(torch.tensor([[12,1]]),type(torch.tensor([[12,1]]))) # tensor([[12,  1]]) <class 'torch.Tensor'> 다차원 텐서

print('\n Tensor 속성확인 (텐서의 차원 수 확인)')
print(torch.tensor([[12,1]]).dim())
print(torch.tensor([[12,1]]).ndim)

t=torch.tensor([[1,2,3],[4,5,6]])
print('shape:', t.shape)
print('dtype:', t.dtype)
# 2
# 2
# shape: torch.Size([2, 3])
# dtype: torch.int64


# 파이토치에서 노드와 노드를 연결하는 것은 엣지.
print('\n 파이썬, 넘파이 파이토치간 형 변환 가능')
print(7)
print(torch.tensor(7)) # 1차원 텐서: 스칼라. 상수를 스칼라로
print(torch.tensor(7).item()) # 텐서의 스칼라 값을 다시 상수로 변환
print(torch.tensor([1,2]).numpy()) # 텐서를 넘파이 타입으로

arr=np.array([1,2])
torch_arr=torch.tensor(arr)
print("torch_arr: ",torch_arr) # tensor([1, 2])
print(torch.from_numpy(arr)) # tensor([1, 2])

print('\n\n========사칙연산 가능========')
# torch.add()   .substract(). multyply(). divide()
torch_result=torch.add(torch_arr,5)
print("torch_arry에 값 더하기",torch_result) #tensor([6, 7])

np_result=np.add(torch_result.numpy(),2)
print("torch_result를 np로 바꾼 후 더하기",np_result) #[8 9]

print()
v1=torch.tensor(1.0)
print('변경 전 v1: ',v1,id(v1)) #변경 전 v1:  tensor(1.) 2298648358352
v1.fill_(100) # 객체를 새로 만든게 아니라 값을 치환한 것.
# fill_는 치환하는 메서드 => copy_() add_() sub_() div_() mul_():in-place 연산
print("변경 후 v1: ", v1,id(v1)) #변경 후 v1:  tensor(100.) 2298648358352
v1=100 # 값을 따로 지정하면 새로운 객체를 참조
print("변경 후 v1: ",v1,id(v1)) #변경 후 v1:  100 140706012590296

print()
v1=torch.tensor(1.0)
print(v1.data_ptr()) # 실제 data 저장 위치 출력
v1.copy_(torch.tensor(123.0))
print(v1.data_ptr())
print('v1:',v1)

v2=torch.ones((2,)) #ones: 1로 채우기. v2: tensor([1., 1.])
print("v2:", v2)
print(v2.data_ptr(),'\n')
v2.copy_(torch.tensor([30.0, 40.0]))
print('v2: ',v2)
print(v2.data_ptr(),'\n')


aa=torch.zeros((2,1))
print("2행 1열인 aa를 0으로 채우기:\n",aa)
aa.copy_(torch.ones((2,1)))
print('aa값을 1로 채운 후 출력:\n',aa)
aa.add_(torch.tensor([[2.0],[3.0]]))
print('aa: \n',aa)
# add와 add_의 차이!


#sub_(),mul(),div_()도 동일
print('난수 처리======')
torch.manual_seed(42) # 고정 난수 재현
print(torch.rand(1)) #tensor([0.8823])

# 균등 분포
print(torch.empty(2).uniform_(0,1)) #tensor([0.9150, 0.3829])
print(torch.empty(30000).uniform_(0,1).mean()) #tensor(0.4998)

# 정규분포
print(torch.normal(mean=0.0,std=1.0,size=[3])) #tensor([-1.5401,  0.5087,  0.2231])
print(torch.normal(mean=0.0,std=1.0,size=[30000]).mean()) #tensor(-0.0020)

# GPU 텐서와 Numpy 배열에서 알아둘 점
# Pytorch GPU 텐서는 GPU 연산과 자동 미분(Autograd)을 지원하지만,
# Numpy 배열은 CPU연산만 지원하므로 장치간 볍ㄴ환과 메모리 공유 동작에 주의
if torch.cuda.is_available():
    gpu_tensor=torch.tensor([1,2,3],device='cuda') # gpu에서 텐서를 생성
    np_from_gpu=gpu_tensor.cpu().numpy() # GPU텐서를 CPU로 이동 후 Numpy 배열로 변환
    # numpy 배열은 cpu메모리만 사용 가능해서 파이토치 텐서는 GPU로 옮겨야 gpu 가속을 받음
    # numpy 쓰려면 gpu 텐서를 CPU로 변환먼저 해줘야함
    print(f'gpu 텐써 -> 넘파이 배열로 변환: {np_from_gpu}')

else:
    print('CUDA 지원 안함')

