# 🏗️ K8s Network Debugger - Архитектура

## 📋 Обзор

K8s Network Debugger - это AI-powered инструмент для диагностики сетевых проблем в Kubernetes кластерах. Система использует Local AI для анализа без внешних API, извлекая знания непосредственно из кластера.

## 🎯 Основные принципы

- **🔒 Безопасность**: Никаких внешних API, все данные остаются в кластере
- **🧠 Local AI**: Умный анализ на основе извлеченных знаний из Kubernetes
- **⚡ Производительность**: Реальные тесты связности и производительности
- **🎨 Современный UI**: React + TypeScript интерфейс
- **🔧 CLI**: Удобный командный интерфейс

## 🏛️ Архитектура системы

```
┌─────────────────────────────────────────────────────────────────┐
│                    K8s Network Debugger                        │
├─────────────────────────────────────────────────────────────────┤
│  🌐 Frontend (React + TypeScript)                              │
│  ├── Dashboard - главная панель                                │
│  ├── NetworkMap - визуализация топологии                       │
│  ├── AIChat - интерактивный AI-помощник                        │
│  └── Navigation - навигация                                    │
├─────────────────────────────────────────────────────────────────┤
│  🔧 Backend (FastAPI + Python)                                 │
│  ├── API Layer                                                 │
│  │   ├── /api/v1/analysis - анализ сети                       │
│  │   ├── /api/v1/ai - AI рекомендации                         │
│  │   ├── /api/v1/kubernetes - K8s интеграция                  │
│  │   └── /api/v1/visualization - визуализация                 │
│  ├── Services Layer                                            │
│  │   ├── KubernetesService - работа с K8s API                 │
│  │   ├── NetworkAnalyzer - анализ сетевых проблем             │
│  │   ├── LocalAIAnalyzer - AI анализ                          │
│  │   ├── KnowledgeExtractor - извлечение знаний               │
│  │   └── PerformanceTester - тесты производительности         │
│  └── Core Layer                                                │
│      ├── Config - конфигурация                                 │
│      └── Logging - логирование                                 │
├─────────────────────────────────────────────────────────────────┤
│  🧠 Local AI Engine                                            │
│  ├── Rule Engine - правила анализа                             │
│  ├── Pattern Matcher - поиск паттернов                         │
│  ├── Statistical Analyzer - статистический анализ              │
│  └── Knowledge Base - база знаний                              │
├─────────────────────────────────────────────────────────────────┤
│  ⚡ Performance Testing                                        │
│  ├── Ping Tests - тесты латентности                            │
│  ├── HTTP Tests - тесты HTTP производительности                │
│  ├── DNS Tests - тесты DNS разрешения                          │
│  └── Bandwidth Tests - тесты пропускной способности            │
├─────────────────────────────────────────────────────────────────┤
│  🔍 Knowledge Extraction                                       │
│  ├── Network Patterns - паттерны сети                          │
│  ├── Common Issues - частые проблемы                           │
│  ├── Best Practices - лучшие практики                          │
│  ├── Resource Relationships - связи ресурсов                   │
│  ├── Performance Baselines - базовые показатели                │
│  └── Security Patterns - паттерны безопасности                 │
├─────────────────────────────────────────────────────────────────┤
│  ☸️ Kubernetes Integration                                     │
│  ├── kubectl commands - выполнение команд                      │
│  ├── API calls - прямые вызовы API                             │
│  ├── Event analysis - анализ событий                           │
│  ├── Log analysis - анализ логов                               │
│  └── Metrics collection - сбор метрик                          │
└─────────────────────────────────────────────────────────────────┘
```

## 📁 Структура проекта

```
knd/
├── 📁 backend/                    # Backend сервисы
│   ├── 📁 api/                    # API endpoints
│   │   ├── analysis.py            # Анализ сети
│   │   ├── ai.py                  # AI рекомендации
│   │   ├── kubernetes.py          # K8s интеграция
│   │   └── visualization.py       # Визуализация
│   ├── 📁 services/               # Бизнес-логика
│   │   ├── kubernetes_service.py  # Работа с K8s
│   │   ├── network_analyzer.py    # Анализ сети
│   │   ├── local_ai_engine.py     # Local AI
│   │   ├── knowledge_extractor.py # Извлечение знаний
│   │   └── performance_tester.py  # Тесты производительности
│   ├── 📁 core/                   # Основные компоненты
│   │   ├── config.py              # Конфигурация
│   │   └── logging.py             # Логирование
│   └── app.py                     # FastAPI приложение
├── 📁 frontend/                   # React frontend
│   ├── 📁 src/
│   │   ├── 📁 components/         # React компоненты
│   │   │   ├── Dashboard.tsx      # Главная панель
│   │   │   ├── NetworkMap.tsx     # Карта сети
│   │   │   ├── AIChat.tsx         # AI чат
│   │   │   └── Navigation.tsx     # Навигация
│   │   ├── 📁 stores/             # Zustand stores
│   │   │   └── networkStore.ts    # Состояние сети
│   │   ├── 📁 types/              # TypeScript типы
│   │   │   └── network.ts         # Типы сети
│   │   └── App.tsx                # Главный компонент
│   └── package.json               # Frontend зависимости
├── 📁 k8s/                        # Kubernetes манифесты
│   ├── namespace.yaml             # Namespace
│   ├── deployment.yaml            # Deployment
│   ├── rbac.yaml                  # RBAC
│   └── agent-daemonset.yaml       # DaemonSet агенты
├── 📁 test-applications/          # Тестовые приложения
│   ├── api-gateway.yaml           # API Gateway
│   ├── orders-service.yaml        # Orders Service
│   ├── payment-service.yaml       # Payment Service
│   ├── user-service.yaml          # User Service
│   └── network-policy-*.yaml      # Network Policies
├── 📄 real_cli.py                 # CLI инструмент
├── 📄 main.py                     # Точка входа
├── 📄 requirements.txt            # Python зависимости
├── 📄 Dockerfile                  # Docker образ
├── 📄 docker-compose.yml          # Docker Compose
├── 📄 Makefile                    # Автоматизация
└── 📄 README.md                   # Документация
```

## 🔄 Поток данных

### 1. **Инициация анализа**
```
User → CLI/Web → API → NetworkAnalyzer
```

### 2. **Сбор данных**
```
NetworkAnalyzer → KubernetesService → kubectl → K8s API
```

### 3. **Извлечение знаний**
```
KnowledgeExtractor → K8s API → Patterns/Issues/Best Practices
```

### 4. **AI анализ**
```
LocalAIAnalyzer → Rule Engine → Pattern Matcher → Statistical Analyzer
```

### 5. **Тесты производительности**
```
PerformanceTester → kubectl exec → Pods → Network Tests
```

### 6. **Генерация рекомендаций**
```
Knowledge Base → Solutions → Recommendations
```

## 🧠 Local AI Engine

### **Rule Engine**
- **Статические правила**: Базовые правила анализа
- **Динамические правила**: Правила на основе извлеченных знаний
- **Контекстные правила**: Правила для конкретного кластера

### **Pattern Matcher**
- **DNS Patterns**: Паттерны DNS проблем
- **Connectivity Patterns**: Паттерны проблем связности
- **Performance Patterns**: Паттерны проблем производительности
- **Security Patterns**: Паттерны проблем безопасности

### **Statistical Analyzer**
- **Latency Analysis**: Анализ латентности
- **Packet Loss Analysis**: Анализ потерь пакетов
- **Success Rate Analysis**: Анализ успешности соединений
- **Trend Analysis**: Анализ трендов

### **Knowledge Base**
- **Common Issues**: База частых проблем
- **Solutions**: База решений
- **Best Practices**: База лучших практик
- **Troubleshooting Steps**: Пошаговые инструкции

## ⚡ Performance Testing

### **Connectivity Tests**
- **Ping Tests**: ICMP тесты с измерением RTT
- **HTTP Tests**: HTTP запросы с измерением времени ответа
- **DNS Tests**: DNS разрешение с измерением времени
- **Bandwidth Tests**: Тесты пропускной способности (iperf)

### **Metrics Collection**
- **Latency Metrics**: Средняя, минимальная, максимальная латентность
- **Packet Loss Metrics**: Процент потерь пакетов
- **Success Rate Metrics**: Процент успешных соединений
- **Throughput Metrics**: Пропускная способность

## 🔍 Knowledge Extraction

### **Network Patterns**
- **NetworkPolicy Patterns**: Анализ политик сети
- **Service Patterns**: Анализ сервисов
- **Pod Network Patterns**: Анализ сетевых настроек подов

### **Common Issues**
- **Event Analysis**: Анализ событий кластера
- **Log Analysis**: Анализ логов подов
- **Metrics Analysis**: Анализ метрик

### **Best Practices**
- **Successful Configurations**: Анализ успешных конфигураций
- **Optimal Settings**: Анализ оптимальных настроек
- **Performance Patterns**: Анализ производительных паттернов

## 🚀 Развертывание

### **Development**
```bash
make dev          # Запуск в режиме разработки
make test         # Запуск тестов
make lint         # Проверка кода
```

### **Production**
```bash
make build        # Сборка образов
make deploy-k8s   # Развертывание в K8s
make deploy-docker # Развертывание через Docker Compose
```

### **CLI Usage**
```bash
python3 real_cli.py analyze -n default     # Анализ namespace
python3 real_cli.py check                  # Проверка подключения
python3 real_cli.py pods -n test-apps      # Список подов
```

## 🔧 Конфигурация

### **Environment Variables**
- `KND_ENV`: Окружение (development/production)
- `KND_LOG_LEVEL`: Уровень логирования
- `REDIS_HOST`: Хост Redis
- `REDIS_PORT`: Порт Redis

### **Kubernetes RBAC**
- **ServiceAccount**: `knd-backend`
- **ClusterRole**: Чтение ресурсов K8s
- **ClusterRoleBinding**: Привязка роли к аккаунту

## 📊 Мониторинг

### **Health Checks**
- **API Health**: Проверка доступности API
- **K8s Connection**: Проверка подключения к кластеру
- **AI Engine Health**: Проверка работы AI движка

### **Metrics**
- **Analysis Count**: Количество анализов
- **Issue Detection Rate**: Частота обнаружения проблем
- **Performance Test Results**: Результаты тестов производительности

## 🔮 Roadmap

### **Phase 1: MVP** ✅
- [x] Basic network analysis
- [x] Local AI engine
- [x] Performance testing
- [x] CLI interface
- [x] Web interface

### **Phase 2: Advanced Features** 🚧
- [ ] Real-time monitoring
- [ ] WebSocket updates
- [ ] Advanced visualization
- [ ] Machine learning patterns

### **Phase 3: Enterprise** 📋
- [ ] Multi-cluster support
- [ ] Advanced security analysis
- [ ] Integration with monitoring tools
- [ ] Enterprise features

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Add tests
5. Submit pull request

## 📄 License

MIT License - see LICENSE file for details
