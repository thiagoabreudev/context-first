# Architecture: IAD-8 - Use Cases (Application Layer)

## Visão Geral

Esta issue implementa a **Application Layer** seguindo **Clean Architecture**, adicionando Use Cases que orquestram operações CRUD de Projects e Demands. A implementação completa a estrutura de 3 camadas já iniciada em IAD-6 (Domain) e IAD-7 (Infrastructure).

### Estado Atual (Antes)

```
┌─────────────────────────────────────┐
│        main.py (FastAPI)            │
│  - Health check endpoint            │
│  - TODO: Routers (IAD-8)            │
└─────────────────┬───────────────────┘
                  │ (gap - sem use cases)
                  ↓
┌─────────────────────────────────────┐
│    Application Layer (IAD-7)        │
│  - IProjectRepository               │
│  - IDemandRepository                │
│  - IMetaspecRepository              │
│  - ICheckpointRepository            │
└─────────────────┬───────────────────┘
                  ↓ depends on
┌─────────────────────────────────────┐
│      Domain Layer (IAD-6)           │
│  - Project, Demand entities         │
│  - ContextBudget, DemandStatus      │
│  - Domain exceptions (parcial)      │
└─────────────────────────────────────┘
                  ↑ implemented by
┌─────────────────────────────────────┐
│  Infrastructure Layer (IAD-7)       │
│  - MongoProjectRepository           │
│  - MongoDemandRepository            │
│  - MongoMetaspecRepository          │
│  - MongoCheckpointRepository        │
└─────────────────────────────────────┘
```

**Problema**: Não há camada de **Application** para orquestrar lógica. Controllers (IAD-9) ficariam acoplados diretamente aos repositories.

### Estado Futuro (Depois do IAD-8)

```
┌─────────────────────────────────────┐
│  Interfaces Layer (main.py)         │
│  - FastAPI app                      │
│  - Health check                     │
│  - TODO: Routers (IAD-9)            │
└─────────────────┬───────────────────┘
                  ↓ depends on
┌─────────────────────────────────────┐
│   Application Layer (USE CASES)     │ ← IAD-8 (NOVO)
│                                     │
│  DTOs:                              │
│  - CreateProjectInput/Output        │
│  - UpdateProjectInput/Output        │
│  - CreateDemandInput/Output         │
│  - TransitionDemandStatusInput      │
│                                     │
│  Use Cases:                         │
│  - CreateProjectUseCase             │
│  - GetProjectUseCase                │
│  - UpdateProjectUseCase             │
│  - DeleteProjectUseCase             │
│  - CreateDemandUseCase              │
│  - GetDemandUseCase                 │
│  - UpdateDemandUseCase              │
│  - TransitionDemandStatusUseCase    │
│  - DeleteDemandUseCase              │
│                                     │
│  Interfaces (já existe):            │
│  - IProjectRepository               │
│  - IDemandRepository                │
└─────────────────┬───────────────────┘
                  ↓ depends on
┌─────────────────────────────────────┐
│      Domain Layer (ENHANCED)        │ ← IAD-8 (complementado)
│                                     │
│  Entities:                          │
│  - Project (já existe)              │
│  - Demand (já existe)               │
│  - Metaspec, Checkpoint             │
│                                     │
│  Value Objects:                     │
│  - ContextBudget (já existe)        │
│  - DemandStatus (já existe)         │
│  - EntityId (NOVO - funções ID)     │
│                                     │
│  Exceptions (NOVO):                 │
│  - ProjectNotFoundError             │
│  - InvalidContextBudgetError        │
│  - InsufficientContextBudgetError   │
│  - DemandNotFoundError              │
│  - InvalidStatusTransitionError     │
│  - MetaspecNotFoundError            │
│  - InvalidMetaspecError             │
│  - CheckpointNotFoundError          │
└─────────────────────────────────────┘
                  ↑ implemented by
┌─────────────────────────────────────┐
│  Infrastructure Layer               │
│  - MongoProjectRepository           │
│  - MongoDemandRepository            │
│  - MongoMetaspecRepository          │
│  - MongoCheckpointRepository        │
└─────────────────────────────────────┘
```

## Clean Architecture - Dependency Rule

### The Dependency Rule (Fundamental)

```
┌──────────────────────────────────────────────────┐
│                                                  │
│  ┌────────────────────────────────────────┐    │
│  │                                        │    │
│  │  ┌──────────────────────────────┐     │    │
│  │  │                              │     │    │
│  │  │  ┌────────────────────┐      │     │    │
│  │  │  │                    │      │     │    │
│  │  │  │   Domain Layer     │      │     │    │
│  │  │  │   (Entities)       │      │     │    │
│  │  │  │   NO DEPENDENCIES  │      │     │    │
│  │  │  │                    │      │     │    │
│  │  │  └────────────────────┘      │     │    │
│  │  │          ↑                   │     │    │
│  │  │          │ depends on        │     │    │
│  │  │  Application Layer            │     │    │
│  │  │  (Use Cases, DTOs)            │     │    │
│  │  │                              │     │    │
│  │  └──────────────────────────────┘     │    │
│  │                  ↑                    │    │
│  │                  │ depends on          │    │
│  │  Infrastructure Layer                  │    │
│  │  (MongoDB Repositories)                │    │
│  │                                        │    │
│  └────────────────────────────────────────┘    │
│                      ↑                          │
│                      │ depends on               │
│  Interfaces Layer (FastAPI Controllers)        │
│                                                  │
└──────────────────────────────────────────────────┘
```

**Regras:**
1. **Domain** não depende de ninguém (puramente business logic)
2. **Application** depende APENAS de Domain
3. **Infrastructure** depende de Application + Domain
4. **Interfaces** depende de Application + Domain

### Validação de Dependências

**✅ Dependências Permitidas:**
```python
# Application Layer
from domain.entities.project import Project              # ✅ OK
from domain.value_objects.context_budget import ContextBudget  # ✅ OK
from domain.exceptions import ProjectNotFoundError       # ✅ OK
from application.interfaces.i_project_repository import IProjectRepository  # ✅ OK

# Infrastructure Layer
from application.interfaces.i_project_repository import IProjectRepository  # ✅ OK
from domain.entities.project import Project              # ✅ OK
from motor.motor_asyncio import AsyncIOMotorDatabase     # ✅ OK (external)
```

**❌ Dependências Proibidas:**
```python
# Domain Layer
from application.use_cases import CreateProjectUseCase   # ❌ NEVER
from infrastructure.persistence.mongodb import MongoProjectRepository  # ❌ NEVER
from motor.motor_asyncio import AsyncIOMotorDatabase     # ❌ NEVER

# Application Layer
from infrastructure.persistence.mongodb import MongoProjectRepository  # ❌ NEVER
# (Application só conhece IProjectRepository, não implementação)
```

## Diagrama de Componentes

```mermaid
graph TB
    subgraph "Interfaces Layer (IAD-9 - Future)"
        API[FastAPI Controllers]
    end

    subgraph "Application Layer (IAD-8 - This Issue)"
        UC1[CreateProjectUseCase]
        UC2[GetProjectUseCase]
        UC3[UpdateProjectUseCase]
        UC4[DeleteProjectUseCase]
        UC5[CreateDemandUseCase]
        UC6[GetDemandUseCase]
        UC7[UpdateDemandUseCase]
        UC8[TransitionDemandStatusUseCase]
        UC9[DeleteDemandUseCase]

        DTO1[ProjectDTOs]
        DTO2[DemandDTOs]

        IFACE1[IProjectRepository]
        IFACE2[IDemandRepository]
    end

    subgraph "Domain Layer (IAD-6 + IAD-8)"
        ENT1[Project Entity]
        ENT2[Demand Entity]
        VO1[ContextBudget]
        VO2[DemandStatus]
        VO3[EntityId]
        EXC[Domain Exceptions]
    end

    subgraph "Infrastructure Layer (IAD-7)"
        REPO1[MongoProjectRepository]
        REPO2[MongoDemandRepository]
        DB[(MongoDB)]
    end

    %% Dependencies (top to bottom)
    API -.->|depends on| UC1
    API -.->|depends on| UC2

    UC1 -->|depends on| IFACE1
    UC1 -->|depends on| ENT1
    UC1 -->|depends on| VO1
    UC1 -->|depends on| VO3
    UC1 -->|depends on| EXC
    UC1 -->|uses| DTO1

    UC5 -->|depends on| IFACE1
    UC5 -->|depends on| IFACE2
    UC5 -->|depends on| ENT1
    UC5 -->|depends on| ENT2
    UC5 -->|depends on| VO3
    UC5 -->|depends on| EXC
    UC5 -->|uses| DTO2

    REPO1 -.->|implements| IFACE1
    REPO2 -.->|implements| IFACE2
    REPO1 -->|depends on| ENT1
    REPO2 -->|depends on| ENT2
    REPO1 -->|persists to| DB
    REPO2 -->|persists to| DB

    ENT1 -->|uses| VO1
    ENT2 -->|uses| VO2
```

## Estrutura de Diretórios Proposta

### Antes (IAD-7)
```
packages/backend/src/
├── domain/
│   ├── __init__.py
│   ├── entities/
│   │   ├── __init__.py
│   │   ├── project.py
│   │   ├── demand.py
│   │   ├── metaspec.py
│   │   └── checkpoint.py
│   ├── value_objects/
│   │   ├── __init__.py
│   │   ├── context_budget.py
│   │   └── demand_status.py
│   └── exceptions.py          # (antigo, não organizado)
│
├── application/
│   └── interfaces/
│       ├── __init__.py
│       ├── i_project_repository.py
│       ├── i_demand_repository.py
│       ├── i_metaspec_repository.py
│       └── i_checkpoint_repository.py
│
└── infrastructure/
    └── persistence/
        └── mongodb/
            ├── __init__.py
            ├── mongo_project_repository.py
            ├── mongo_demand_repository.py
            ├── mongo_metaspec_repository.py
            └── mongo_checkpoint_repository.py
```

### Depois (IAD-8) - **NOVO**

```
packages/backend/src/
├── domain/
│   ├── __init__.py
│   ├── entities/
│   │   ├── __init__.py
│   │   ├── project.py
│   │   ├── demand.py
│   │   ├── metaspec.py
│   │   └── checkpoint.py
│   │
│   ├── value_objects/
│   │   ├── __init__.py
│   │   ├── context_budget.py
│   │   ├── demand_status.py
│   │   └── entity_id.py                    # ✨ NOVO (IAD-8)
│   │
│   └── exceptions/                         # ✨ NOVO (IAD-8 - organizado)
│       ├── __init__.py
│       ├── base.py                         # DomainException
│       ├── project_exceptions.py           # Project errors
│       ├── demand_exceptions.py            # Demand errors
│       ├── metaspec_exceptions.py          # Metaspec errors
│       └── checkpoint_exceptions.py        # Checkpoint errors
│
├── application/
│   ├── __init__.py
│   │
│   ├── dtos/                               # ✨ NOVO (IAD-8)
│   │   ├── __init__.py
│   │   ├── project_dtos.py                 # Input/Output DTOs
│   │   └── demand_dtos.py                  # Input/Output DTOs
│   │
│   ├── use_cases/                          # ✨ NOVO (IAD-8)
│   │   ├── __init__.py
│   │   │
│   │   # Project Use Cases (4)
│   │   ├── create_project_use_case.py
│   │   ├── get_project_use_case.py
│   │   ├── update_project_use_case.py
│   │   ├── delete_project_use_case.py
│   │   │
│   │   # Demand Use Cases (5)
│   │   ├── create_demand_use_case.py
│   │   ├── get_demand_use_case.py
│   │   ├── update_demand_use_case.py
│   │   ├── transition_demand_status_use_case.py
│   │   └── delete_demand_use_case.py
│   │
│   └── interfaces/                         # (já existe - IAD-7)
│       ├── __init__.py
│       ├── i_project_repository.py
│       ├── i_demand_repository.py
│       ├── i_metaspec_repository.py
│       └── i_checkpoint_repository.py
│
└── infrastructure/
    └── persistence/
        └── mongodb/
            ├── __init__.py
            ├── mongo_project_repository.py
            ├── mongo_demand_repository.py
            ├── mongo_metaspec_repository.py
            └── mongo_checkpoint_repository.py
```

**Novo Total de Arquivos (IAD-8)**:
- ✨ 1 arquivo: `domain/value_objects/entity_id.py`
- ✨ 5 arquivos: `domain/exceptions/*.py`
- ✨ 2 arquivos: `application/dtos/*.py`
- ✨ 9 arquivos: `application/use_cases/*.py`
- **Total**: 17 arquivos novos

## Padrões e Melhores Práticas

### 1. Use Case Pattern

**Estrutura Padrão:**
```python
# application/use_cases/create_project_use_case.py
from dataclasses import dataclass
from application.interfaces.i_project_repository import IProjectRepository
from domain.entities.project import Project
from domain.value_objects.context_budget import ContextBudget
from domain.value_objects.entity_id import generate_project_id
from domain.exceptions import InvalidContextBudgetError
from application.dtos.project_dtos import CreateProjectInput, CreateProjectOutput


class CreateProjectUseCase:
    """
    Use Case: Criar novo projeto com budget padrão.

    Responsabilidades:
    - Validar inputs
    - Criar entidade Project
    - Gerar ID único
    - Persistir via repository
    - Retornar DTO
    """

    def __init__(self, project_repository: IProjectRepository):
        """
        Dependency Injection via constructor.

        Args:
            project_repository: Port (interface) para persistência
        """
        self._project_repo = project_repository

    async def execute(
        self,
        input_dto: CreateProjectInput
    ) -> CreateProjectOutput:
        """
        Executa caso de uso.

        Args:
            input_dto: Dados de entrada validados

        Returns:
            DTO com projeto criado

        Raises:
            InvalidContextBudgetError: Se budget inválido
        """
        # 1. Validações de negócio
        if input_dto.context_budget_max_tokens <= 0:
            raise InvalidContextBudgetError(
                "context_budget_max_tokens must be positive"
            )

        # 2. Criar entidade (Domain Layer)
        project = Project(
            id=generate_project_id(),  # Use case gera ID
            name=input_dto.name,
            description=input_dto.description,
            owner_id=input_dto.owner_id,
            context_budget=ContextBudget(
                max_tokens=input_dto.context_budget_max_tokens,
                used_tokens=0
            )
        )

        # 3. Persistir (Infrastructure Layer via interface)
        saved = await self._project_repo.create(project)

        # 4. Retornar DTO
        return CreateProjectOutput.from_entity(saved)
```

**Princípios:**
- ✅ **SRP**: Use case tem UMA responsabilidade (criar projeto)
- ✅ **DIP**: Depende de interface (`IProjectRepository`), não implementação
- ✅ **OCP**: Extensível via novas implementações de repository
- ✅ **ISP**: Interface segregada (só métodos necessários)

### 2. DTO Pattern

**Input DTO (Request):**
```python
# application/dtos/project_dtos.py
from dataclasses import dataclass
from typing import Optional


@dataclass
class CreateProjectInput:
    """
    Input DTO para criar projeto.

    Attributes:
        name: Nome do projeto
        description: Descrição detalhada
        owner_id: ID do usuário dono
        context_budget_max_tokens: Budget máximo (default 200k)
    """
    name: str
    description: str
    owner_id: str
    context_budget_max_tokens: int = 200000  # Default


@dataclass
class UpdateProjectInput:
    """
    Input DTO para atualizar projeto (partial update).

    Attributes:
        project_id: ID do projeto (obrigatório)
        name: Novo nome (opcional)
        description: Nova descrição (opcional)
        context_budget_max_tokens: Novo budget (opcional)
    """
    project_id: str  # Obrigatório
    name: Optional[str] = None  # Opcional (partial update)
    description: Optional[str] = None
    context_budget_max_tokens: Optional[int] = None
```

**Output DTO (Response):**
```python
@dataclass
class ProjectOutput:
    """
    Output DTO para projeto.

    Contém todos os campos (nunca opcional).
    Usado em: Create, Get, Update responses.
    """
    id: str
    name: str
    description: str
    owner_id: str
    context_budget_max_tokens: int
    context_budget_used_tokens: int
    context_budget_percentage_used: float
    created_at: str  # ISO 8601
    updated_at: Optional[str]  # ISO 8601

    @classmethod
    def from_entity(cls, project: Project) -> 'ProjectOutput':
        """
        Factory method: converte Entity → DTO.

        Args:
            project: Entidade de domínio

        Returns:
            DTO para serialização (API, CLI, etc)
        """
        return cls(
            id=project.id,
            name=project.name,
            description=project.description,
            owner_id=project.owner_id,
            context_budget_max_tokens=project.context_budget.max_tokens,
            context_budget_used_tokens=project.context_budget.used_tokens,
            context_budget_percentage_used=project.context_budget.percentage_used,
            created_at=project.created_at.isoformat(),
            updated_at=project.updated_at.isoformat() if project.updated_at else None
        )


# Aliases (clarity)
CreateProjectOutput = ProjectOutput
GetProjectOutput = ProjectOutput
UpdateProjectOutput = ProjectOutput
```

**Princípios:**
- ✅ **Immutability**: DTOs são dataclasses (imutáveis por padrão)
- ✅ **Separation**: DTOs ≠ Entities (diferentes propósitos)
- ✅ **Partial Updates**: Input DTOs de Update têm campos opcionais
- ✅ **Complete Responses**: Output DTOs sempre completos

### 3. ID Generation Pattern

**Funções Centralizadas:**
```python
# domain/value_objects/entity_id.py
import uuid


def generate_project_id() -> str:
    """
    Gera ID único para Project.

    Returns:
        ID no formato: proj_xxxxxxxxxxxx (12 chars)

    Example:
        >>> generate_project_id()
        'proj_a1b2c3d4e5f6'
    """
    return f"proj_{uuid.uuid4().hex[:12]}"


def generate_demand_id() -> str:
    """Gera ID único para Demand."""
    return f"dem_{uuid.uuid4().hex[:12]}"


def generate_metaspec_id() -> str:
    """Gera ID único para Metaspec."""
    return f"spec_{uuid.uuid4().hex[:12]}"


def generate_checkpoint_id() -> str:
    """Gera ID único para Checkpoint."""
    return f"ckpt_{uuid.uuid4().hex[:12]}"
```

**Uso nos Use Cases:**
```python
from domain.value_objects.entity_id import generate_project_id

class CreateProjectUseCase:
    async def execute(self, input_dto):
        project = Project(
            id=generate_project_id(),  # ✅ Use case gera
            name=input_dto.name,
            # ...
        )
```

**Testabilidade:**
```python
# tests/unit/application/use_cases/test_create_project_use_case.py
from unittest.mock import patch

async def test_create_project_success():
    with patch('domain.value_objects.entity_id.generate_project_id',
               return_value='proj_test123'):
        result = await use_case.execute(input_dto)
        assert result.id == 'proj_test123'  # ✅ ID mockado
```

**Princípios:**
- ✅ **Centralized**: Funções em um único local
- ✅ **Testable**: Fácil de mockar
- ✅ **Readable**: IDs com prefixo (proj_, dem_, spec_, ckpt_)
- ✅ **Domain Pure**: Entities não dependem de uuid

### 4. Exception Handling Pattern

**Hierarquia de Exceptions:**
```python
# domain/exceptions/base.py
class DomainException(Exception):
    """Base para todas as exceptions de domínio."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


# domain/exceptions/project_exceptions.py
class ProjectNotFoundError(DomainException):
    """Projeto não encontrado."""
    def __init__(self, project_id: str):
        super().__init__(f"Project not found: {project_id}")
        self.project_id = project_id


class InsufficientContextBudgetError(DomainException):
    """Budget insuficiente."""
    def __init__(self, required: int, available: int):
        super().__init__(
            f"Insufficient budget. Required: {required}, Available: {available}"
        )
        self.required = required
        self.available = available
```

**Uso nos Use Cases:**
```python
class CreateDemandUseCase:
    async def execute(self, input_dto):
        # 1. Buscar projeto
        project = await self._project_repo.get_by_id(input_dto.project_id)
        if not project:
            raise ProjectNotFoundError(input_dto.project_id)  # ✅

        # 2. Validar budget (se demand especificar)
        if input_dto.estimated_tokens:
            if not project.can_consume_tokens(input_dto.estimated_tokens):
                raise InsufficientContextBudgetError(
                    required=input_dto.estimated_tokens,
                    available=project.context_budget.remaining_tokens
                )  # ✅
```

**Princípios:**
- ✅ **Domain-Driven**: Exceptions no Domain Layer
- ✅ **Hierarchy**: Todas herdam de `DomainException`
- ✅ **Rich Information**: Exceptions carregam dados contextuais
- ✅ **Testable**: Exceptions podem ser assertadas em tests

## Dependências Externas

### Já Instaladas (IAD-6, IAD-7)
```txt
# Backend Python
fastapi==0.109.0
motor==3.3.2           # MongoDB async driver
pymongo==4.6.1         # Required by Motor
pydantic==2.5.3        # Validation
```

### Necessárias para IAD-8
**Nenhuma nova dependência** ✅

Usaremos apenas Python stdlib:
- `dataclasses` (DTOs)
- `typing` (type hints)
- `asyncio` (async/await)
- `uuid` (ID generation)
- `datetime` (timestamps)

## Restrições e Suposições

### Restrições

1. **Clean Architecture Obrigatória**
   - Domain não pode depender de Application ou Infrastructure
   - Application só conhece interfaces (ports), não implementações
   - Dependency Rule deve ser respeitada

2. **No ORM**
   - Não usar SQLAlchemy, Tortoise, Beanie
   - Repositories usam Motor (MongoDB driver) diretamente
   - Entities != MongoDB documents (transformação nos repositories)

3. **Async Everywhere**
   - Use cases são `async def`
   - Repositories são `async` (Motor)
   - Testes usam `pytest-asyncio`

4. **Type Safety**
   - Todos os DTOs têm type hints
   - Use cases têm type hints em signatures
   - MyPy compliance (quando configurado)

5. **Testing Isolation**
   - Unit tests com mocks (não MongoDB real)
   - Integration tests (IAD-7) já cobrem repositories
   - Coverage >= 80% (target: 95%)

### Suposições

1. **Demand sem budget próprio**
   - Demand não tem `context_budget` field
   - Consome tokens do Project pai
   - Validação de budget é no Project

2. **No cascade delete (MVP)**
   - DeleteProject não verifica demands
   - DeleteProject não deleta demands automaticamente
   - Demands órfãos são permitidos (simplifica MVP)

3. **No List use cases (ainda)**
   - `ListUserProjectsUseCase` adia para IAD-9
   - `ListProjectDemandsUseCase` adia para IAD-9
   - Foco em CRUD básico (Create, Get, Update, Delete)

4. **Repository methods (IAD-7)**
   - `get_by_id()` (não `find_by_id()`)
   - `create()` + `update()` (não `save()` genérico)
   - Usar métodos existentes do IAD-7

## Trade-offs e Alternativas

### Trade-off 1: Flat vs Nested Structure

**Decisão**: Flat structure (`use_cases/create_project_use_case.py`)

**Alternativa**: Nested (`use_cases/project/create.py`)

| Flat Structure | Nested Structure |
|---|---|
| ✅ Simples | ⚠️ Mais complexo |
| ✅ Imports curtos | ❌ Imports longos |
| ✅ Navegação direta | ⚠️ Mais navegação |
| ⚠️ Fica confuso com 30+ files | ✅ Organizado para 100+ files |

**Justificativa**: MVP tem 9 use cases. Flat é suficiente. Migrar para nested em Phase 2 se crescer.

### Trade-off 2: DTOs vs Pydantic Models

**Decisão**: dataclasses (DTOs)

**Alternativa**: Pydantic BaseModel

| dataclasses | Pydantic BaseModel |
|---|---|
| ✅ Stdlib (zero deps) | ⚠️ Dependency (já instalada) |
| ✅ Leve | ⚠️ Mais pesado |
| ❌ Sem validação runtime | ✅ Validação runtime |
| ❌ Sem serialização JSON | ✅ JSON serialization built-in |

**Justificativa**: Application Layer não precisa de validação runtime (FastAPI controllers validam com Pydantic). DTOs são mais leves.

**Future**: Se precisar de validação em use cases, migrar para Pydantic.

### Trade-off 3: Use Case gera ID vs Domain gera ID

**Decisão**: Use Case gera ID

**Alternativa**: Domain Entity gera ID (no `__post_init__`)

| Use Case gera | Domain gera |
|---|---|
| ✅ Domain puro (sem uuid) | ❌ Domain depende de uuid |
| ✅ Fácil de mockar tests | ⚠️ Precisa mockar import |
| ✅ Explícito | ⚠️ "Mágico" (hidden) |
| ⚠️ Use case precisa lembrar | ✅ Sempre consistente |

**Justificativa**: Domain puro > convenção. Use case orquestra, gera ID é orquestração.

### Trade-off 4: Partial Update vs Full Update

**Decisão**: Partial Update (campos opcionais)

**Alternativa**: Full Update (todos obrigatórios)

| Partial Update | Full Update |
|---|---|
| ✅ Flexível (só o que muda) | ❌ Verboso (repetir tudo) |
| ✅ Padrão REST (PATCH) | ⚠️ Padrão REST (PUT) |
| ⚠️ Use case verifica `if is not None` | ✅ Use case simples (replace) |
| ✅ Cliente envia menos dados | ❌ Cliente envia tudo |

**Justificativa**: Partial update é mais user-friendly. API (IAD-9) será mais fácil de usar.

## Architecture Decision Records (ADRs)

### ADR-001: Use Case gera IDs

**Status**: Accepted

**Context**: Precisamos gerar IDs únicos para entities (Project, Demand, Metaspec, Checkpoint).

**Decision**: Use Cases geram IDs usando funções centralizadas em `domain/value_objects/entity_id.py`.

**Consequences**:
- ✅ Domain Layer permanece puro (não depende de `uuid` library)
- ✅ IDs mockáveis em unit tests (via `patch()`)
- ✅ Orquestração explícita (Use Case tem controle)
- ⚠️ Use Case precisa sempre chamar função (não esquecer)

**Alternatives Considered**:
- Domain gera ID (no `__post_init__`): Rejeitado (Domain impuro)
- Repository gera ID: Rejeitado (viola Dependency Rule)

---

### ADR-002: Partial Updates com Optional Fields

**Status**: Accepted

**Context**: UpdateProjectUseCase e UpdateDemandUseCase precisam permitir atualização parcial de campos.

**Decision**: Input DTOs de Update usam `Optional[T]` para todos os campos (exceto ID).

**Consequences**:
- ✅ API REST mais flexível (PATCH semantics)
- ✅ Cliente envia só o que quer mudar
- ⚠️ Use Case precisa verificar `if field is not None` antes de atualizar
- ⚠️ Não há distinção entre "não enviar" vs "enviar None"

**Alternatives Considered**:
- Full Update (todos obrigatórios): Rejeitado (verboso, user-unfriendly)
- Sentinel values (MISSING): Rejeitado (complexo para MVP)

---

### ADR-003: Flat Structure para Use Cases (MVP)

**Status**: Accepted (revisável em Phase 2)

**Context**: Decidir organização de arquivos: flat (`use_cases/create_project_use_case.py`) vs nested (`use_cases/project/create.py`).

**Decision**: Flat structure para MVP (9 use cases).

**Consequences**:
- ✅ Navegação simples
- ✅ Imports curtos (`from application.use_cases import CreateProjectUseCase`)
- ⚠️ Pode ficar confuso se crescer para 30+ use cases
- ⚠️ Migrar para nested se necessário em Phase 2

**Alternatives Considered**:
- Nested structure: Rejeitado para MVP (overengineering)
- Feature-based grouping: Rejeitado (YAGNI para 9 use cases)

---

### ADR-004: dataclasses para DTOs (não Pydantic)

**Status**: Accepted

**Context**: Escolher tecnologia para DTOs: dataclasses stdlib vs Pydantic BaseModel.

**Decision**: Usar dataclasses (stdlib) para Application Layer DTOs.

**Consequences**:
- ✅ Zero dependencies novas
- ✅ Leve e rápido
- ❌ Sem validação runtime
- ❌ Sem serialização JSON automática
- ⚠️ Pydantic será usado em Interfaces Layer (IAD-9 - FastAPI controllers)

**Alternatives Considered**:
- Pydantic BaseModel: Rejeitado para Application Layer (overkill)
- attrs: Rejeitado (YAGNI - dataclasses suficientes)

---

### ADR-005: Demand sem Context Budget Próprio

**Status**: Accepted

**Context**: Definir se Demand tem budget próprio ou consome do Project.

**Decision**: Demand não tem `context_budget` field. Consome tokens do Project pai.

**Consequences**:
- ✅ Budget centralizado no Project (single source of truth)
- ✅ Lógica mais simples (menos campos)
- ✅ Use Cases de Demand não precisam gerenciar budget
- ⚠️ Se precisar de budget por Demand, refatorar em Phase 2

**Alternatives Considered**:
- Demand com budget próprio: Rejeitado (complexidade desnecessária para MVP)
- Budget compartilhado entre Demands: Accepted (arquitetura atual)

---

### ADR-006: No Cascade Delete (MVP)

**Status**: Accepted (revisável em Phase 2)

**Context**: Definir comportamento de DeleteProjectUseCase quando há demands.

**Decision**: DeleteProject não verifica demands, não bloqueia, não faz cascade. Demands órfãos são permitidos.

**Consequences**:
- ✅ Implementação simples (menos código)
- ✅ Sem lógica de cascade complexa
- ⚠️ Pode gerar demands órfãos no banco
- ⚠️ Se virar problema, adicionar validação ou cascade em Phase 2

**Alternatives Considered**:
- Bloquear delete se houver demands: Rejeitado (UX ruim para MVP)
- Cascade delete (Use Case deleta demands): Rejeitado (complexidade)
- Cascade delete (MongoDB referential integrity): Não disponível (MongoDB não tem constraints)

---

### ADR-007: Adiar List Use Cases para IAD-9

**Status**: Accepted

**Context**: Issue menciona "ListUserProjectsUseCase" mas foca em CRUD básico.

**Decision**: Não implementar List use cases no IAD-8. Adiar para IAD-9 quando API REST precisar de endpoints de listagem.

**Consequences**:
- ✅ Escopo reduzido (9 use cases ao invés de 11+)
- ✅ Foco em CRUD básico (Create, Get, Update, Delete)
- ⚠️ IAD-9 precisará adicionar:
  - `ListUserProjectsUseCase`
  - `ListProjectDemandsUseCase`
  - Métodos aos repositories (`find_by_owner()`, `find_by_project()`)

**Alternatives Considered**:
- Implementar List agora: Rejeitado (YAGNI - IAD-9 ainda não precisa)

## Consequências Negativas

1. **Verbosidade**
   - Clean Architecture requer muitos arquivos (17 novos)
   - Pode parecer "overengineering" para CRUD simples
   - **Mitigação**: Separação clara de responsabilidades compensa na manutenibilidade

2. **Learning Curve**
   - Time precisa entender Clean Architecture
   - Desenvolvedores acostumados com "fat controllers" podem estranhar
   - **Mitigação**: Documentação clara, código bem comentado

3. **Partial Update Ambiguity**
   - `Optional[str]` não diferencia "não enviar" vs "enviar None"
   - Cliente pode enviar `{"name": null}` e não atualizar nada
   - **Mitigação**: Documentação de API (IAD-9) deixará claro: "não enviar campo = manter atual"

4. **No Cascade Delete**
   - Demands órfãos podem acumular no banco
   - Pode gerar inconsistências de dados
   - **Mitigação**: Adicionar validação ou cascade em Phase 2 quando virar problema real

5. **Test Coverage Overhead**
   - 80% coverage mínimo significa ~18 test files (2 por use case)
   - Manutenção de mocks pode ser trabalhosa
   - **Mitigação**: Fixtures compartilhadas (`conftest.py`) reduzem duplicação

## Principais Arquivos a Serem Criados/Editados

### Domain Layer (6 arquivos)

**Novos:**
1. `src/domain/value_objects/entity_id.py` - Funções de geração de IDs
2. `src/domain/exceptions/__init__.py` - Exports de exceptions
3. `src/domain/exceptions/base.py` - DomainException base
4. `src/domain/exceptions/project_exceptions.py` - Project errors (3)
5. `src/domain/exceptions/demand_exceptions.py` - Demand errors (2)
6. `src/domain/exceptions/metaspec_exceptions.py` - Metaspec errors (2)
7. `src/domain/exceptions/checkpoint_exceptions.py` - Checkpoint errors (1)

**Editados:**
- ❌ Nenhum (Domain Layer já completo do IAD-6)

### Application Layer (11 arquivos)

**Novos:**
1. `src/application/dtos/__init__.py`
2. `src/application/dtos/project_dtos.py` - Input/Output DTOs
3. `src/application/dtos/demand_dtos.py` - Input/Output DTOs
4. `src/application/use_cases/__init__.py`
5. `src/application/use_cases/create_project_use_case.py`
6. `src/application/use_cases/get_project_use_case.py`
7. `src/application/use_cases/update_project_use_case.py`
8. `src/application/use_cases/delete_project_use_case.py`
9. `src/application/use_cases/create_demand_use_case.py`
10. `src/application/use_cases/get_demand_use_case.py`
11. `src/application/use_cases/update_demand_use_case.py`
12. `src/application/use_cases/transition_demand_status_use_case.py`
13. `src/application/use_cases/delete_demand_use_case.py`

**Editados:**
- ❌ Nenhum (interfaces já existem do IAD-7)

### Tests (18 arquivos)

**Novos:**
1. `tests/unit/application/use_cases/conftest.py` - Fixtures (mocks)
2. `tests/unit/application/use_cases/test_create_project_use_case.py`
3. `tests/unit/application/use_cases/test_get_project_use_case.py`
4. `tests/unit/application/use_cases/test_update_project_use_case.py`
5. `tests/unit/application/use_cases/test_delete_project_use_case.py`
6. `tests/unit/application/use_cases/test_create_demand_use_case.py`
7. `tests/unit/application/use_cases/test_get_demand_use_case.py`
8. `tests/unit/application/use_cases/test_update_demand_use_case.py`
9. `tests/unit/application/use_cases/test_transition_demand_status_use_case.py`
10. `tests/unit/application/use_cases/test_delete_demand_use_case.py`

**Total**: **35 arquivos novos** (7 domain + 13 application + 10 tests + 5 __init__.py)

## Next Steps (Após IAD-8)

1. **IAD-9: API REST (FastAPI Controllers)**
   - Criar routers para Projects e Demands
   - Injetar Use Cases via Dependency Injection
   - Usar Pydantic para validação de requests
   - Mapear Domain Exceptions → HTTP status codes

2. **IAD-10: Frontend Setup (Nuxt 3)**
   - Consumir API REST do IAD-9
   - Criar pages para Projects e Demands
   - State management com Pinia

3. **IAD-12: Agno Framework + AI Agents**
   - Spec Writer Agent (Sonnet)
   - Architect Agent (Opus)
   - Context Collector Agent (Haiku)

---

**Status**: Aguardando revisão e aprovação do usuário para prosseguir com implementação
