# RGA 사용자 메뉴얼

**프로젝트의 목적**: 이 프로젝트는 SARS-CoV-2 관련 데이터를 처리하고 Relative growth analyais(RGA) 분석을 하는 것입니다. 본 메뉴얼은 Docker를 설치하고 RGA를 실행하는 방법을 안내합니다. 

## Quick Start
0. 입력 파일 준비

""/media/kdca/DATA/IPDB_RGA_DATA" 에 tsv 포맷을 저장해 둡니다.
입력파일 형식은 "SARS-CoV-2_merged.tsv"을 참고 합니다.
결과파일도 ""/media/kdca/DATA/IPDB_RGA_DATA"에 생성됩니다.

1. command 실행

2. Working directory 이동

	(base) kdca@kdca-Precision-7920-Tower:/$ cd media/kdca/DATA/IPDB_RGA_DATA

3. Docker image load

	(base) kdca@kdca-Precision-7920-Tower:/media/kdca/DATA/IPDB_RGA_DATA$ docker load -i rga_image_v0.3.tar

3-1. Docker image 확인 (rga 0.2)

	(base) kdca@kdca-Precision-7920-Tower:/media/kdca/DATA/IPDB_RGA_DATA$ docker images
	REPOSITORY                TAG                      IMAGE ID       CREATED         SIZE
	rga                       0.3                      3e9883f271b3     11 minutes ago   2.93GB

4. Docker image 실행

	(base) kdca@kdca-Precision-7920-Tower:/media/kdca/DATA/IPDB_RGA_DATA$ docker run -it -v /media/kdca/DATA/IPDB_RGA_DATA:/vol rga:0.3 bash

5. RGA 스크립트 실행

	root@a1962a1df943:/app# python main.py -i /vol/SARS-CoV-2_merged.tsv -o /vol

6.. 결과 확인

	탐색기에서 "/media/kdca/DATA/IPDB_RGA_DATA" 폴더에 생성된 이미지(.png) 파일을 확인합니다.



## 설치 방법

### Ubuntu에서 Docker 이미지 실행

1. **tar 파일 다운받기**: 먼저, 제공된 Docker 이미지 tar 파일을 시스템이 다운로드 합니다. 

2. **Docker 이미지 로드**: 

   다운로드한 Docker 이미지 tar 파일을 Docker에 로드합니다. 이 명령어는 tar 파일에 저장된 Docker 이미지를 현재 Docker 시스템으로 가져옵니다.

   ```bash
   docker load -i rga_image.tar
   ```

   이 명령어가 성공적으로 완료되면, Docker 이미지를 사용할 준비가 완료됩니다.

3. **Docker 이미지 확인**

   현재 시스템에 설치된 Docker 이미지를 확인합니다. `docker images` 명령어를 사용하여 방금 로드한 이미지를 포함한 모든 Docker 이미지를 볼 수 있습니다.

   ```bash
   docker images
   ```

   이 명령어를 실행하면, 이미지 목록이 출력됩니다. 이 중에 `rga:0.1` 이미지가 표시되는지 확인하세요.

4. **Docker 컨테이너 실행** 

   이제 `rga` Docker 이미지를 기반으로 컨테이너를 실행할 수 있습니다. 이 단계에서는 호스트 시스템의 특정 디렉토리를 Docker 컨테이너에 연결하여, 파일을 읽고 쓸 수 있도록 합니다.

   ```bash
   docker run -it -v [write_your_host_directory_path]:/vol rga:0.2 bash
   ```

   예시:

   ```bash
   docker run -itv /home/shpark/Mygit/rga/data/:/vol rga:0.1 bash
   ```

   컨테이너 안에 접속한 후, 필요한 작업을 진행할 수 있습니다.



## 실행 스크립트 (main.py) 예시

`main.py`에서 각 스크립트를 한꺼번에 실행하도록 구성할 수 있습니다. 예시:

```bash
python main.py -i ./SARS-CoV-2_merged.tsv -o output_path
```



## 실행 파라미터

아래는 `rga` 스크립트 실행 시 사용할 수 있는 파라미터의 설명입니다. 각 파라미터는 분석에 필요한 입력 값들을 설정하는 데 사용됩니다. 

|      | options        | Alias | description                     | default     |
| ---- | -------------- | ----- | ------------------------------- | ----------- |
| 1    | --input_file   | -i    | Input file path                 | required    |
| 2    | --output_file  | -o    | Output file path                | Required    |
| 3    | --month        | -m    | Month for analysis              | 6           |
| 4    | --variant      | -v    | Variant name                    | HK.3        |
| 5    | --generation   | -g    | Generation time                 | 5.2         |
| 6    | --reproduction | -r    | Reproduction number             | 1           |
| 7    | --region       | -rg   | Region                          | South Korea |
| 8    | --help         |       | Show this help message and exit |             |

* `--input_file` 예시: date, lineage, (region)열로 구성된 CSV 파일 

  |      | date       | lineage   | (region)    |
  | ---- | ---------- | --------- | ----------- |
  | 1    | 2023-04-01 | B.1.1.7   | South Korea |
  | 2    | 2023-05-15 | HK.3      | South Korea |
  | 3    | 2023-06-20 | B.1.617.2 | South Korea |
  | ...  |            |           |             |

  

## 기본 디렉터리 구조

```bash
rga/docker
├── Dockerfile
├── README.md
├── main.py
├── modules
│   ├── __init__.py
│   ├── base_classes.py       # 분석에 필요한 기본 클래스 정의
│   ├── plot.py               # RGA 시각화 관련 함수
│   ├── prep.py               # 스크립트에서 사용하는 데이터 로드, 필터링, 처리 함수
│   ├── rga.py                # RGA 분석 함수
│   └── utils.py              # 기타 유틸리티 함수들
└── requirements.txt
```

* **Dockerfile**: Docker 이미지를 빌드하기 위한 명령어를 포함하고 있습니다. 환경 설정, 패키지 설치 및 애플리케이션 실행 방법 등을 정의합니다.

* **README.md**: 프로젝트에 대한 설명, 사용 방법, 설치 지침 등을 포함한 문서입니다.

* **main.py**: 스크립트를 실행하는 메인 파일입니다.

* **modules/**: 프로젝트에서 사용되는 공통 함수 및 모듈이 포함된 디렉토리입니다. `prep.py`, `utils.py`등와 같은 파일을 통해 여러 스크립트에서 재사용할 수 있는 함수들을 정의합니다.

- **requirements.txt**: RGA 분석에서 사용하는 Python 패키지와 버전을 관리하는 파일입니다.



## 권장 사항

- **의존성 관리**: 

  `requirements.txt` 파일을 사용해 프로젝트에서 사용하는 Python 패키지와 버전을 관리합니다. 



## 추가 팁

- **Docker**를 사용하는 경우, 컨테이너 안에서 Python 환경을 설정하고, 모든 의존성을 미리 설치하여 항상 같은 환경에서 스크립트를 실행할 수 있습니다.

- **도움말**: 스크립트에 `--help` 옵션으로 사용법을 확인 가능합니다.

  ```bash
  python main.py --help
