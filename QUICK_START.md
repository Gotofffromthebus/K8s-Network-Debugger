# 🚀 K8s Network Debugger - Быстрый старт

## 📋 Что у нас есть

✅ **Полная архитектура проекта** - Backend, Frontend, CLI, Kubernetes манифесты  
✅ **Реальный код** - KubernetesService, NetworkAnalyzer, API endpoints  
✅ **Тестовые приложения** - Готовые YAML для демонстрации  
✅ **Автоматические скрипты** - Настройка кластера одной командой  

## 🎯 Быстрый старт (5 минут)

### 1. Проверка системы
```bash
./check_system.sh
```

### 2. Настройка тестового кластера
```bash
./setup_cluster.sh
```

### 3. Тестирование KND
```bash
# Проверка подключения
python3 real_cli.py check

# Анализ тестового namespace
python3 real_cli.py analyze -n test-apps

# Список подов
python3 real_cli.py pods -n test-apps

# Список сервисов
python3 real_cli.py services -n test-apps

# NetworkPolicy
python3 real_cli.py policies -n test-apps
```

### 4. Веб-интерфейс
```bash
python3 web_demo.py
# Откройте: http://localhost:8081
```

## 🔧 Что делает setup_cluster.sh

1. **Проверяет зависимости** - kubectl, Docker, Kind
2. **Создает кластер** - Kind cluster с именем "knd-test"
3. **Развертывает приложения** - 4 тестовых сервиса
4. **Применяет NetworkPolicy** - Создает проблемы для демонстрации
5. **Проверяет развертывание** - Показывает статус всех компонентов

## 📦 Тестовые приложения

- **api-gateway** - API Gateway сервис
- **orders-service** - Сервис заказов  
- **payment-service** - Сервис платежей
- **user-service** - Сервис пользователей

## 🛡️ NetworkPolicy для демонстрации

- **deny-all** - Блокирует весь трафик (создает проблемы)
- **allow-api-to-payment** - Разрешает трафик от API Gateway к Payment Service

## 🎯 Сценарии тестирования

### Сценарий 1: Обнаружение проблем
```bash
# Применяем deny-all политику
kubectl apply -f test-applications/network-policy-deny-all.yaml

# Анализируем проблемы
python3 real_cli.py analyze -n test-apps
```

### Сценарий 2: Исправление проблем
```bash
# Применяем исправление
kubectl apply -f test-applications/network-policy-allow-api.yaml

# Проверяем результат
python3 real_cli.py analyze -n test-apps
```

## 🌐 Веб-интерфейс

После запуска `python3 web_demo.py` доступны:

- **http://localhost:8081/** - Главная панель
- **http://localhost:8081/api/analyze** - API анализа
- **http://localhost:8081/api/topology** - API топологии
- **http://localhost:8081/api/recommendations** - AI рекомендации

## 🔍 Примеры использования

### CLI команды
```bash
# Полный анализ с JSON выводом
python3 real_cli.py analyze -n test-apps -o json

# Список подов с подробностями
python3 real_cli.py pods -n test-apps

# Тест связности между подами
python3 real_cli.py test-connectivity api-gateway payment-service -n test-apps

# AI рекомендации
python3 real_cli.py recommendations -n test-apps
```

### Веб-интерфейс
1. Откройте http://localhost:8081
2. Нажмите "Анализировать" для запуска анализа
3. Нажмите "AI-рекомендации" для получения советов
4. Нажмите "Показать топологию" для визуализации

## 🚀 Следующие шаги

После успешного тестирования:

1. **AI интеграция** - Подключить OpenAI API
2. **Frontend разработка** - Создать полноценный React интерфейс
3. **DaemonSet агенты** - Реализовать сетевые тесты
4. **Production deployment** - Развернуть в реальном кластере

## 🆘 Устранение проблем

### Проблема: kubectl не найден
```bash
# macOS
brew install kubectl

# Linux
curl -LO https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl
chmod +x kubectl
sudo mv kubectl /usr/local/bin/
```

### Проблема: Docker не запущен
```bash
# Запустите Docker Desktop
# Или на Linux:
sudo systemctl start docker
```

### Проблема: Kind не найден
```bash
# macOS
brew install kind

# Linux
curl -Lo ./kind https://kind.sigs.k8s.io/dl/v0.20.0/kind-linux-amd64
chmod +x ./kind
sudo mv ./kind /usr/local/bin/kind
```

### Проблема: Кластер не создается
```bash
# Удалите существующий кластер
kind delete cluster --name knd-test

# Создайте заново
kind create cluster --name knd-test
```

## 📚 Дополнительные ресурсы

- **Документация**: setup_test_cluster.md
- **Тестовые приложения**: test-applications/
- **Kubernetes манифесты**: k8s/
- **CLI помощь**: python3 real_cli.py --help

---

🎉 **Готово! Теперь у вас есть полноценный тестовый кластер для разработки K8s Network Debugger!**

