 # Лабораторная работа №1 (часть 1): Настройка окружения и знакомство с базовыми концепциями распределённых систем

Выполнил: Студент 4 курса *Машков К.А.*

### Этап 1: Подготовка базового окружения

В качестве серверной ОС используем Ubuntu Server: 22.04 LTS

### Этап 2: Установка и настройка Docker

Установка Docker:

```bash
sudo apt update && sudo apt upgrade -y

sudo apt install apt-transport-https ca-certificates curl software-properties-common

# Добавим репозиторий с Docker в apt
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg
echo "deb [arch=amd64 signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Обновим список пакетов apt
sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io
```

Dockerfile для Nginx

```dockerfile
FROM nginx:alpine

# Копируем index.html в root папку nginx
COPY index.html /usr/share/nginx/html/index.html

EXPOSE 80 
```

index.html:

```html
<!DOCTYPE html>
<html>
<head>
    <title>Лабораторная работа №1</title>
    <meta charset="utf-8">
</head>
</body>
    <h1>Привет! Этот сервер работает в docker!</h1>
    <p>Автор: Машков Кирилл</p>
    <p>Группа: Пин-б-о-22-1</p>
    <p>Дата: <span id="date"></span></p>
    
    <script>
        document.getElementById('date').textContent = new Date().toLocaleDateString();
    </script>
</body>
</html>
```

Сборка изображения и запуск контейнера:

```bash
# Собираем изображение docker
docker build -t test-nginx .

# Запуск контейнера
docker run -d -p 8080:80 --name nginx-test-container test-nginx
```

Запущенные контейнеры:
```bash
docker ps

CONTAINER ID   IMAGE      COMMAND                  CREATED          STATUS         PORTS                                     NAMES
48d4bgc67dr6   test-nginx "/docker-entrypoint.…"   16 seconds ago   Up 15 seconds   0.0.0.0:8080->80/tcp, [::]:8080->80/tcp   nginx-container
```

Постучимся на сервер при помощи утилиты cURL
```bash
curl http://localhost:8080

Вывод:
<!DOCTYPE html>
<html>
<head>
    <title>Лабораторная работа №1</title>
    <meta charset="utf-8">
</head>
</body>
    <h1>Привет! Этот сервер работает в docker!</h1>
    <p>Автор: Машков Кирилл</p>
    <p>Группа: Пин-б-о-22-1</p>
    <p>Дата: <span id="date"></span></p>
    
    <script>
        document.getElementById('date').textContent = new Date().toLocaleDateString();
    </script>
</body>
</html>
```


### Этап 3: Установка Minikube и kubectl

```bash 
# Установка Minikube
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube

# Установка kubectl
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl

# Запуск Minikube
minikube start --driver=docker

# Проверка через kubectl
kubectl cluster-info
Kubernetes control plane is running at https://192.168.49.2:8443
CoreDNS is running at https://192.168.49.2:8443/api/v1/namespaces/kube-system/services/kube-dns:dns/proxy

kubectl get nodes
NAME       STATUS   ROLES           AGE     VERSION
minikube   Ready    control-plane   3m33s   v1.34.0

kubectl get pods -A
NAMESPACE     NAME                                READY   STATUS    RESTARTS       AGE
default       nginx-deployment-85f8885f8f-fx79v   1/1     Running   0              1h
default       nginx-deployment-85f8885f8f-gxgth   1/1     Running   0              1h
default       nginx-deployment-85f8885f8f-lfdlt   1/1     Running   0              1h
kube-system   coredns-66bc5c9577-48n2s            1/1     Running   0              1h
kube-system   etcd-minikube                       1/1     Running   0              1h
kube-system   kube-apiserver-minikube             1/1     Running   0              1h
kube-system   kube-controller-manager-minikube    1/1     Running   0              1h
kube-system   kube-proxy-zwbch                    1/1     Running   0              1h
kube-system   kube-scheduler-minikube             1/1     Running   0              1h
kube-system   storage-provisioner                 1/1     Running   1 (1h ago)   1h
```


### Этап 4: Демонстрация ключевых концепций

Создадим манифест Kubernetes

nginx-deployment.yaml:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-deployment
  labels:
    app: nginx
spec:
  replicas: 1
  selector:
    matchLabels:
      app: nginx
  template:
    metadata:
      labels:
        app: nginx
    spec:
      containers:
      - name: nginx
        image: my-nginx
        ports:
        - containerPort: 80
```

nginx-service.yaml:
```yaml
apiVersion: v1
kind: Service
metadata:
  name: nginx-service
spec:
  selector:
    app: nginx
  ports:
    - protocol: TCP
      port: 80
      targetPort: 80
  type: NodePort
```


Развернем приложение с созданным манифестом:

```bash
kubectl apply -f nginx-deployment.yaml
kubectl apply -f nginx-service.yaml

kubectl get deployments
NAME               READY   UP-TO-DATE   AVAILABLE   AGE
nginx-deployment   3/3     3            3           5m35s

kubectl get pods
NAME                                READY   STATUS    RESTARTS   AGE
nginx-deployment-85f8885f8f-g9lfn   1/1     Running   0          3m13s
nginx-deployment-85f8885f8f-gxgth   1/1     Running   0          20s
nginx-deployment-85f8885f8f-lfdlt   1/1     Running   0          20s

kubectl get services
NAME            TYPE        CLUSTER-IP      EXTERNAL-IP   PORT(S)        AGE
kubernetes      ClusterIP   10.96.0.1       <none>        443/TCP        11m
nginx-service   NodePort    10.101.237.87   <none>        80:31838/TCP   5m31s
```


Реплицируем приложение:

```bash
# Увеличиваем количество реплик до 3
kubectl scale deployment nginx-deployment --replicas=3

# Проверим результат
kubectl get pods -w
NAME                                READY   STATUS    RESTARTS   AGE
nginx-deployment-85f8885f8f-9kp6x   1/1     Running   0          110s
nginx-deployment-85f8885f8f-nrpfg   1/1     Running   0          4s
nginx-deployment-85f8885f8f-vr88c   1/1     Running   0          4s
```


Проверим отказоустойчивость системы:

```bash
kubectl delete pod $(kubectl get pods -l app=nginx -o jsonpath='{.items[0].metadata.name}')

# Проверим, восстановился ли под
kubectl get pods -w
NAME                                READY   STATUS    RESTARTS   AGE
nginx-deployment-85f8885f8f-g9lfn   1/1     Running   0          8s
nginx-deployment-85f8885f8f-nrpfg   1/1     Running   0          44s
nginx-deployment-85f8885f8f-vr88c   1/1     Running   0          44s
```


Проверка доступности:

```bash
kubectl get service nginx-service
NAME            TYPE       CLUSTER-IP      EXTERNAL-IP   PORT(S)        AGE
nginx-service   NodePort   10.101.237.87   <none>        80:31838/TCP   2m38s

minikube service nginx-service
┌───────────┬───────────────┬─────────────┬───────────────────────────┐
│ NAMESPACE │     NAME      │ TARGET PORT │            URL            │
├───────────┼───────────────┼─────────────┼───────────────────────────┤
│ default   │ nginx-service │ 80          │ http://192.168.49.2:31838 │
└───────────┴───────────────┴─────────────┴───────────────────────────┘
🎉  Opening service default/nginx-service in default browser...
```


# Лабораторная работа №1 (часть 1): Знакомство с HDFS и Spark Cluster

### Этап 1: Установка и настройка Hadoop HDFS и Spark

Установим Java

``` bash
sudo apt install openjdk-11-jdk -y
```


Создадим пользователя и настроим окружение

```bash
sudo adduser hadoop

sudo usermod -aG sudo hadoop
\Adding user `hadoop' ...
Adding new group `hadoop' (1001) ...
Adding new user `hadoop' (1001) with group `hadoop' ...
Creating home directory `/home/hadoop' ...
Copying files from `/etc/skel' ...
passwd: password updated successfully
Changing the user information for hadoop

su - hadoop

# Установим значение переменной JAVA_HOME
update-alternatives --list java
/usr/lib/jvm/java-11-openjdk-amd64/bin/java

export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
export PATH=$PATH:$JAVA_HOME/bin

echo $JAVA_HOME
/usr/lib/jvm/java-11-openjdk-amd64
```


Установка Hadoop

```bash
# Скачиваем Hadoop через wget
cd /tmp
wget https://downloads.apache.org/hadoop/common/hadoop-3.3.6/hadoop-3.3.6.tar.gz

# Распакуем
sudo tar -xzf hadoop-3.3.6.tar.gz -C /opt/
sudo mv /opt/hadoop-3.3.6 /opt/hadoop
sudo chown -R $USER:$USER /opt/hadoop

# Проверим статус установки
/opt/hadoop/bin/hadoop version
```

Настройка Hadoop (псевдо-распределенный режим)

Создаем конфигурационные файлы:

hadoop-env.sh:
```bash
nano /opt/hadoop/etc/hadoop/hadoop-env.sh
bash
export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
export HADOOP_HOME=/opt/hadoop
export HADOOP_CONF_DIR=$HADOOP_HOME/etc/hadoop
```

core-site.xml:
```bash
nano /opt/hadoop/etc/hadoop/core-site.xml
xml
<configuration>
    <property>
        <name>fs.defaultFS</name>
        <value>hdfs://localhost:9000</value>
    </property>
</configuration>
```

hdfs-site.xml:
```bash
nano /opt/hadoop/etc/hadoop/hdfs-site.xml
```

```xml
<configuration>
    <property>
        <name>dfs.replication</name>
        <value>1</value>
    </property>
    <property>
        <name>dfs.namenode.name.dir</name>
        <value>/opt/hadoop/data/namenode</value>
    </property>
    <property>
        <name>dfs.datanode.data.dir</name>
        <value>/opt/hadoop/data/datanode</value>
    </property>
</configuration>
```

Настройка SSH для Hadoop

```bash
# Новый SSH ключ
ssh-keygen -t rsa -P '' -f ~/.ssh/id_rsa
Generating public/private rsa key pair.
Created directory '/home/hadoop/.ssh'.
Your identification has been saved in /home/hadoop/.ssh/id_rsa
Your public key has been saved in /home/hadoop/.ssh/id_rsa.pub
The key fingerprint is:
SHA256:JbFB5Ak1nSu4T42fnOBqpKSYhHTwvOZcMvuX/Pu78Hk hadoop@ubuntu1
The key's randomart image is:
+---[RSA 3072]----+
|      .+B. .     |
| .     o *o      |
|  +    .= ..     |
| . +  . .o.      |
|o . .  .S+       |
|.. =..o + .      |
|.o+o=o.+.= o     |
|o .+. .+o B .E   |
|    .oo..oo*+    |
+----[SHA256]-----+

cat ~/.ssh/id_rsa.pub >> ~/.ssh/authorized_keys
chmod 0600 ~/.ssh/authorized_keys

hadoop@ubuntu1:~$ ssh localhost
ssh: connect to host localhost port 22: Connection refused
```

Форматирование HDFS и запуск

```bash
# Директории нод данных
mkdir -p /opt/hadoop/data/namenode
mkdir -p /opt/hadoop/data/datanode

# Форматируем HDFS
hdfs namenode -format

# Запускаем HDFS сервисы
start-dfs.sh
Starting namenodes on [localhost]
Starting datanodes
Starting secondary namenodes [ubuntu1]

# Проверка сервисов
jps
136818 DataNode
136672 NameNode
137515 Jps
137052 SecondaryNameNode
```


Установка Apache Spark

```bash
# Скачиваем Spark через wget
cd /tmp
wget https://downloads.apache.org/spark/spark-3.5.1/spark-3.5.1-bin-hadoop3.tgz

# Распакуем в /opt
sudo tar -xzf spark-3.5.1-bin-hadoop3.tgz -C /opt/
sudo mv /opt/spark-3.5.1-bin-hadoop3 /opt/spark
sudo chown -R $USER:$USER /opt/spark
```


Запуск Spark кластера

```bash
# Spark Master
/opt/spark/sbin/start-master.sh

# Spark Worker
/opt/spark/sbin/start-worker.sh spark://$(hostname):7077

# Проверяем процессы
jps
136818 DataNode
141824 Master
136672 NameNode
142049 Jps
137052 SecondaryNameNode
141933 Worker
```

### Этап 2: Основы работы с HDFS

Проверим статус HDFS

```bash
hdfs dfsadmin -report
Name: 127.0.0.1:9866 (localhost)
Hostname: ubuntu1.myguest.virtualbox.org
```

Работа с файлами в HDFS

```bash
hdfs dfs -mkdir -p /user/student

# Создадим тестовый файл
echo "Hello HDFS World" > ~/test_data.txt
echo "This is line 2" >> ~/test_data.txt
echo "Line 3 for distributed storage" >> ~/test_data.txt

# Загрузим файл в HDFS
hdfs dfs -put ~/test_data.txt /user/student/

# Посмотрим содержимое директории
hdfs dfs -ls /user/student
Found 1 items
-rw-r--r--   1 hadoop supergroup         63 2025-09-26 21:34 /user/student/test_data.txt

# Посмотрим содержимое файла
hdfs dfs -cat /user/student/test_data.txt
Hello HDFS World
This is line 2
Line 3 for distributed storage

# Копируем файл обратно на хост
hdfs dfs -get /user/student/test_data.txt ~/test_data_copy.txt

# Проверим файл на хосте
cat ~/test_data_copy.txt
Hello HDFS World
This is line 2
Line 3 for distributed storage
```


### Запуск Spark приложения

Веб-интерфейс Spark: http://localhost:8080

Запуск тестового приложения Pi

```bash
SPARK_MASTER="spark://$(hostname):7077"

# Запустим вычисление Pi
spark-submit --master $SPARK_MASTER --class org.apache.spark.examples.SparkPi  $SPARK_HOME/examples/jars/spark-examples_2.12-3.5.1.jar 100
Pi is roughly 3.141592653589793
```
