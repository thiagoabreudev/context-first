# Context: IAD-8 - Use Cases (Application Layer)

## Por Que

**Valor de Negócio:**
- Implementar a camada de Application Layer (Use Cases) que orquestram a lógica de negócio
- Preparar backend para expor APIs REST (IAD-9) consumindo estes use cases
- Habilitar operações CRUD essenciais para Projects e Demands no MVP
- Seguir Clean Architecture: Domain ← Application ← Infrastructure

**Métrica Impactada:**
- Development velocity: Desbloqueia IAD-9 (API REST) e todo desenvolvimento de features
- Code quality: Separação de responsabilidades clara (Domain vs Application vs Infrastructure)
- Testability: Use cases unit testáveis com mocks (sem dependência de MongoDB)

**Persona Atendida:**
- Desenvolvedores (time técnico)
- Plataforma interna: Foundation para features do produto

**Fase:**
- MVP - Foundational (bloqueante para IAD-9, IAD-10, IAD-11...)

## O Que

### Funcionalidades Principais

#### 1. Use Cases de Project (4 total)
- `CreateProjectUseCase`: Criar projeto novo com budget padrão (200k tokens)
- `GetProjectUseCase`: Buscar projeto por ID
- `UpdateProjectUseCase`: Atualizar nome, descrição ou context budget
- `DeleteProjectUseCase`: Deletar projeto (permite cascade de demands conforme discussão)

#### 2. Use Cases de Demand (5 total)
- `CreateDemandUseCase`: Criar demand nova, validar budget do projeto
- `GetDemandUseCase`: Buscar demand por ID
- `UpdateDemandUseCase`: Atualizar título e descrição
- `TransitionDemandStatusUseCase`: Avançar status no workflow SPARC+DD
- `DeleteDemandUseCase`: Deletar demand

#### 3. DTOs (Input/Output)
- Cada use case tem Input DTO (parâmetros) e Output DTO (resultado)
- Input DTOs: Partial updates (campos opcionais em Update)
- Output DTOs: Sempre completos (todos os campos)
- Factory methods: `from_entity()` para converter Entity → DTO

#### 4. Domain Exceptions (8 total)
- Project: `ProjectNotFoundError`, `InvalidContextBudgetError`, `InsufficientContextBudgetError`
- Demand: `DemandNotFoundError`, `InvalidStatusTransitionError`
- Metaspec: `MetaspecNotFoundError`, `InvalidMetaspecError`
- Checkpoint: `CheckpointNotFoundError`

#### 5. ID Generation
- Funções centralizadas: `generate_project_id()`, `generate_demand_id()`
- Use Case gera IDs (não Domain, não Repository)
- Formato: `proj_xxxxxxxxxxxx`, `dem_xxxxxxxxxxxx` (12 chars)

### Comportamento Esperado

**Create Project:**
1. Validar inputs (budget > 0, nome não vazio)
2. Gerar ID único
3. Criar entidade Project com budget padrão (200k tokens)
4. Persistir via repository
5. Retornar DTO com todos os campos

**Create Demand:**
1. Validar que projeto existe
2. Validar que projeto tem budget suficiente (se demand especificar budget)
3. Gerar ID único
4. Criar entidade Demand (status=DRAFT)
5. Persistir via repository
6. Retornar DTO

**Transition Demand Status:**
1. Buscar demand
2. Validar transição (Domain Entity valida lógica)
3. Persistir mudança
4. Retornar DTO atualizado

## Como

### Abordagem Técnica

**Clean Architecture (3 Layers):**

```
┌─────────────────────────────────────┐
│     Interfaces (API/CLI/Web)        │ ← IAD-9
│  (FastAPI Controllers, Routers)     │
└─────────────────┬───────────────────┘
                  ↓ depends on
┌─────────────────────────────────────┐
│    Application Layer (Use Cases)    │ ← IAD-8 (ESTE)
│  - DTOs (Input/Output)              │
│  - Use Cases (orquestração)         │
│  - Interfaces (IProjectRepository)  │
└─────────────────┬───────────────────┘
                  ↓ depends on
┌─────────────────────────────────────┐
│      Domain Layer (Entities)        │ ← IAD-6
│  - Entities (Project, Demand)       │
│  - Value Objects (ContextBudget)    │
│  - Exceptions                        │
│  - Business Rules                    │
└─────────────────────────────────────┘
                  ↑ NO dependencies
┌─────────────────────────────────────┐
│  Infrastructure (Repositories)      │ ← IAD-7
│  - MongoProjectRepository           │
│  - MongoDemandRepository            │
└─────────────────────────────────────┘
```

### Estrutura de Arquivos (Flat Structure)

```
application/
├── __init__.py
├── dtos/
│   ├── __init__.py
│   ├── project_dtos.py       # CreateProjectInput, ProjectOutput, etc
│   └── demand_dtos.py         # CreateDemandInput, DemandOutput, etc
│
├── interfaces/                # (já existe do IAD-7)
│   ├── __init__.py
│   ├── i_project_repository.py
│   └── i_demand_repository.py
│
└── use_cases/
    ├── __init__.py
    │
    # Project Use Cases
    ├── create_project_use_case.py
    ├── get_project_use_case.py
    ├── update_project_use_case.py
    ├── delete_project_use_case.py
    │
    # Demand Use Cases
    ├── create_demand_use_case.py
    ├── get_demand_use_case.py
    ├── update_demand_use_case.py
    ├── transition_demand_status_use_case.py
    └── delete_demand_use_case.py
```

### Padrão de Implementação

**Use Case Pattern:**
```python
class CreateProjectUseCase:
    def __init__(self, project_repo: IProjectRepository):
        self._project_repo = project_repo

    async def execute(self, input_dto: CreateProjectInput) -> CreateProjectOutput:
        # 1. Validations
        # 2. Create Domain Entity
        # 3. Persist via Repository
        # 4. Return Output DTO
```

**DTO Pattern:**
```python
@dataclass
class CreateProjectInput:
    name: str
    description: str
    owner_id: str
    context_budget_max_tokens: int = 200000  # Default

@dataclass
class ProjectOutput:
    id: str
    name: str
    # ... all fields

    @classmethod
    def from_entity(cls, project: Project) -> 'ProjectOutput':
        return cls(id=project.id, ...)
```

### Tecnologias

- **Language**: Python 3.11
- **Async**: asyncio (repositories são async)
- **Type Hints**: dataclasses para DTOs
- **Dependencies**: Dependency Injection (constructor injection)

## Validação contra Meta Specs

- [x] **Alinhado com Clean Architecture**: Use Cases na Application Layer, dependency rule respeitada
- [x] **Segue IAD-6 (Domain)**: Usa entities e value objects já implementados
- [x] **Segue IAD-7 (Repositories)**: Usa interfaces `IProjectRepository`, `IDemandRepository`
- [x] **Prepara IAD-9 (API REST)**: Use cases serão injetados nos controllers FastAPI
- [x] **Testabilidade**: Use cases unit testáveis com mocks (sem MongoDB)
- [x] **SOLID**: SRP (um use case = uma operação), DIP (depende de interfaces)

## Dependências

### Internas (já implementadas)
- `domain.entities.project.Project` (IAD-6)
- `domain.entities.demand.Demand` (IAD-6)
- `domain.value_objects.context_budget.ContextBudget` (IAD-6)
- `domain.value_objects.demand_status.DemandStatus` (IAD-6)
- `domain.exceptions.*` (IAD-8 - criadas no início)
- `application.interfaces.i_project_repository.IProjectRepository` (IAD-7)
- `application.interfaces.i_demand_repository.IDemandRepository` (IAD-7)

### Externas (já instaladas)
- `python 3.11` (typing, dataclasses, asyncio)

### Novas a criar
- `domain.value_objects.entity_id` (funções de geração de IDs)
- `application.dtos.*` (Input/Output DTOs)
- `application.use_cases.*` (9 use cases)

## Restrições

1. **Domain Layer permanece puro**: Não adicionar lógica de negócio em Use Cases
2. **Repository methods**: Usar `get_by_id()`, `create()`, `update()`, `delete()` (IAD-7)
3. **Partial Updates**: Update DTOs têm campos opcionais (Optional[str])
4. **ID Generation**: Use Case gera (não Domain, não Repository)
5. **No ORM**: Repositories usam Motor (MongoDB async driver) diretamente
6. **Testing**: Unit tests com mocks (não integration tests nesta issue)

## Testes

### Unit Tests (pytest + pytest-mock)

**Estrutura:**
```
tests/unit/application/use_cases/
├── conftest.py                        # Fixtures (mock_project_repo, etc)
│
# Project Tests (4 files)
├── test_create_project_use_case.py    # Success + validation errors
├── test_get_project_use_case.py       # Success + not found
├── test_update_project_use_case.py    # Success + not found + partial update
├── test_delete_project_use_case.py    # Success + not found
│
# Demand Tests (5 files)
├── test_create_demand_use_case.py     # Success + project not found + insufficient budget
├── test_get_demand_use_case.py        # Success + not found
├── test_update_demand_use_case.py     # Success + not found
├── test_transition_demand_status_use_case.py  # Success + invalid transition
└── test_delete_demand_use_case.py     # Success + not found
```

**Coverage Target:**
- **Minimum**: 80% (conforme critério de aceitação)
- **Ideal**: 95%+ (all use cases + error scenarios)

**Test Scenarios:**
- ✅ Success path (happy path)
- ✅ Not found errors (ProjectNotFoundError, DemandNotFoundError)
- ✅ Validation errors (InvalidContextBudgetError, InvalidStatusTransitionError)
- ✅ Repository call verification (assert_called_once, assert_not_called)

## Perguntas para Esclarecimento

1. **DeleteProjectUseCase - Cascade Behavior:**
   - Na discussão anterior, definimos que delete de projeto PERMITE cascade (não bloqueia)
   - Mas quem faz o cascade? Use Case ou Repository?
   - **Sugestão**: Use Case busca e deleta demands primeiro, depois projeto (mais explícito)

2. **UpdateProjectUseCase - Context Budget Reduction:**
   - Pode reduzir `max_tokens` se já tiver `used_tokens` > novo `max_tokens`?
   - **Sugestão**: Permitir (MVP simples), validar em Phase 2

3. **CreateDemandInput - Context Budget:**
   - Demand precisa especificar context_budget ao criar ou herda do Project?
   - **Sugestão**: Demand.context_budget é Optional (None = sem limit específico)

4. **ListUserProjectsUseCase e ListProjectDemandsUseCase:**
   - Issue menciona 5 use cases de Project mas só lista 4 (Create, Get, Update, Delete)
   - Falta `ListUserProjectsUseCase`? E `ListProjectDemandsUseCase`?
   - **Sugestão**: Adiar para IAD-9 (quando criar endpoints de listagem) para manter escopo focado

5. **UpdateDemandUseCase vs TransitionDemandStatusUseCase:**
   - Update muda title/description
   - Transition muda status (workflow SPARC+DD)
   - Separados = SRP ✅
   - Confirmar que não queremos `UpdateDemandStatusUseCase` genérico?

## Decisões Arquiteturais

### ADR: Use Case gera IDs (não Domain)

**Context**: Precisamos gerar IDs únicos para entities (Project, Demand)

**Decision**: Use Case gera IDs usando funções centralizadas (`generate_project_id()`)

**Rationale**:
- Domain permanece puro (não depende de uuid library)
- Use Case orquestra (responsabilidade dele)
- Fácil de mockar em tests

**Consequences**:
- ✅ Domain testável sem mocks
- ✅ IDs mockáveis em use case tests
- ⚠️ Use Case precisa sempre gerar ID (não esquecer)

### ADR: Partial Updates (campos opcionais)

**Context**: UpdateProjectUseCase e UpdateDemandUseCase devem permitir partial updates

**Decision**: Input DTOs de Update têm campos `Optional[T]` (exceto ID)

**Rationale**:
- Padrão REST (PATCH)
- Cliente envia só o que quer mudar
- Mais flexível

**Consequences**:
- ✅ API mais flexível
- ✅ Menos dados no request
- ⚠️ Use Case precisa verificar `if field is not None` antes de atualizar

### ADR: Flat Structure para Use Cases

**Context**: Decidir entre flat (`use_cases/`) vs nested (`use_cases/project/`, `use_cases/demand/`)

**Decision**: Flat structure para MVP (9 use cases)

**Rationale**:
- Mais simples
- Imports curtos
- Suficiente para < 20 use cases

**Consequences**:
- ✅ Navegação direta
- ✅ Imports curtos
- ⚠️ Migrar para nested quando > 30 use cases (Phase 2)

---

**Status**: Aguardando revisão e aprovação do usuário para prosseguir para `architecture.md`
