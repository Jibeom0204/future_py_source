"""
그래프: 노드(vertex)와 Edge의 집합으로 이루어진 자료구조
Tree: 계층구조, Root있음, 사이클(순환) 없음, 항상 연결
Graph: 일반 네트워크 구조, Root 없음, 사이클 있음, 연결 비연결 모드 가능
"""
graph={
    'A':('B','C'),
    'B':('D','E'),
    'C':('F'),
    'D':(),
    'E':(),
    'F':(),
}

# Depth First Search: 깊이 우선 탐색 방식 - 재귀 또는 스택으로 구현. 경로추적, 백 트레킹에 적합


def dfsFunc(graph, start, visited):
    visited.append(start) # 현재 노드 방문 기록 저장 # append: 리스트 마지막에 값 추가. 빈 배열에 start에 넘겨받은 A저장
    for next_node in graph[start]: # 이웃노드 탐색: 현재 노드(Start)에 인접한 노드를 확. A(B,C)를 next_node에 저장
        if next_node not in visited: # 아직 방문하지 않은 노드라면
            dfsFunc(graph,next_node,visited) # 재귀 사용

        
visited_dfs=[] # 방문 순서 저장용
dfsFunc(graph,'A',visited_dfs) # 처음에 값을 안넣은 배열을 전달
print("DFS 방문순서 : ",visited_dfs)
# DFS 방문순서 :  ['A', 'B', 'D끝', 'E끝', 'C', 'F끝']

print("\n=============\n")

# Breadth First Search: 너비 우선 탐색 방식 - Queue로 구현. 최단 거리 탐색에 적합
from collections import deque
def bfsFunc(graph,start):
    visited=[start]
    queue=deque([start]) # 큐는 FIFO 구조. 탐색 대기열

    while queue:
        node=queue.popleft() # 가장 먼저 들어온 노드 꺼내기
        for next_node in graph[node]: # 현재 노드와 이웃 노드 확인
            if next_node not in visited: # visited 배열 공간에 존재하지 않으면
                visited.append(next_node) # 방문처리
                queue.append(next_node)# 다음 탐색 대상으로 큐에 추가
    return visited


visited_bfs=bfsFunc(graph,'A')
print("BFS 방문순서 : ",visited_bfs)
# BFS 방문순서 :  ['A', 'B', 'C', 'D', 'E', 'F'] 
# 방문 즉시 큐에 쌓고 먼저 들어온 것 부터 처리(거리<레벨 개념이 생김)