# IAD-8: Use Cases (Application Layer)

**Importante**: Atualize este arquivo conforme progride na implementação.

---

## FASE 1: Domain Layer - Exceptions e ID Generation [Não Iniciada ⏳]

### Descrição
Completar Domain Layer com exceptions organizadas e funções de geração de IDs. Esta fase não tem dependências externas e pode ser testada isoladamente.

### Tarefas

#### 1.1 - Domain Exceptions (8 exceptions) [✅ Completada]
**Status**: Já implementadas no início da sessão

**Arquivos Criados**:
- `src/domain/exceptions/__init__.py` ✅
- `src/domain/exceptions/base.py` ✅
- `src/domain/exceptions/project_exceptions.py` ✅
- `src/domain/exceptions/demand_exceptions.py` ✅
- `src/domain/exceptions/metaspec_exceptions.py` ✅
- `src/domain/exceptions/checkpoint_exceptions.py` ✅

**Exceptions Criadas**:
- `DomainException` (base)
- `ProjectNotFoundError`, `InvalidContextBudgetError`, `InsufficientContextBudgetError`
- `DemandNotFoundError`, `InvalidStatusTransitionError`
- `MetaspecNotFoundError`, `InvalidMetaspecError`
- `CheckpointNotFoundError`

#### 1.2 - Funções de Geração de IDs [Não Iniciada ⏳]
Criar funções centralizadas para gerar IDs únicos com prefixos legíveis.

**Arquivos**:
- `src/domain/value_objects/entity_id.py`

**Funções a Implementar**:
```python
def generate_project_id() -> str:
    """Retorna: proj_xxxxxxxxxxxx"""

def generate_demand_id() -> str:
    """Retorna: dem_xxxxxxxxxxxx"""

def generate_metaspec_id() -> str:
    """Retorna: spec_xxxxxxxxxxxx"""

def generate_checkpoint_id() -> str:
    """Retorna: ckpt_xxxxxxxxxxxx"""
```

**Implementação**:
- Usar `uuid.uuid4().hex[:12]` (12 caracteres)
- Prefixos: `proj_`, `dem_`, `spec_`, `ckpt_`
- Nenhuma dependência externa

**Testes**:
- Unit test: IDs têm formato correto
- Unit test: IDs são únicos (gerar 1000x, verificar duplicatas)
- Unit test: Prefixos corretos

### Comentários
**[1.1]**: Exceptions já criadas e exportadas corretamente no `__init__.py`.

---

## FASE 2: Application Layer - DTOs [Não Iniciada ⏳]

### Descrição
Criar DTOs (Input/Output) usando dataclasses para Projects e Demands. DTOs são contratos entre Use Cases e camada de interfaces (API).

### Tarefas

#### 2.1 - DTOs de Project [Não Iniciada ⏳]

**Arquivos**:
- `src/application/dtos/__init__.py`
- `src/application/dtos/project_dtos.py`

**DTOs a Implementar**:
```python
# Input DTOs
@dataclass
class CreateProjectInput:
    name: str
    description: str
    owner_id: str
    context_budget_max_tokens: int = 200000  # Default

@dataclass
class UpdateProjectInput:
    project_id: str  # Obrigatório
    name: Optional[str] = None  # Opcional (partial update)
    description: Optional[str] = None
    context_budget_max_tokens: Optional[int] = None

# Output DTOs
@dataclass
class ProjectOutput:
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
        """Converte Entity → DTO"""

# Aliases
CreateProjectOutput = ProjectOutput
GetProjectOutput = ProjectOutput
UpdateProjectOutput = ProjectOutput
```

**Testes**:
- Unit test: `from_entity()` converte corretamente
- Unit test: Timestamps em formato ISO 8601
- Unit test: `percentage_used` calculado corretamente

#### 2.2 - DTOs de Demand [Não Iniciada ⏳]

**Arquivos**:
- `src/application/dtos/demand_dtos.py`

**DTOs a Implementar**:
```python
# Input DTOs
@dataclass
class CreateDemandInput:
    project_id: str
    title: str
    description: str

@dataclass
class UpdateDemandInput:
    demand_id: str  # Obrigatório
    title: Optional[str] = None  # Opcional
    description: Optional[str] = None

@dataclass
class TransitionDemandStatusInput:
    demand_id: str
    new_status: DemandStatus  # Enum

# Output DTOs
@dataclass
class DemandOutput:
    id: str
    project_id: str
    title: str
    description: str
    status: str  # Enum value (string)
    created_at: str
    updated_at: Optional[str]

    @classmethod
    def from_entity(cls, demand: Demand) -> 'DemandOutput':
        """Converte Entity → DTO"""

# Aliases
CreateDemandOutput = DemandOutput
GetDemandOutput = DemandOutput
UpdateDemandOutput = DemandOutput
TransitionDemandStatusOutput = DemandOutput
```

**Testes**:
- Unit test: `from_entity()` converte corretamente
- Unit test: Status enum → string
- Unit test: Timestamps em formato ISO 8601

### Comentários
(Adicionar aprendizados e decisões aqui após completar fase)

---

## FASE 3: Application Layer - Project Use Cases [Não Iniciada ⏳]

### Descrição
Implementar 4 use cases de Project (Create, Get, Update, Delete). Cada use case orquestra Domain + Repository.

### Tarefas

#### 3.1 - CreateProjectUseCase [Não Iniciada ⏳]

**Arquivos**:
- `src/application/use_cases/__init__.py`
- `src/application/use_cases/create_project_use_case.py`

**Responsabilidades**:
1. Validar input (budget > 0)
2. Gerar ID único
3. Criar entidade Project
4. Persistir via repository
5. Retornar DTO

**Dependências**:
- `IProjectRepository` (interface)
- `Project` (entity)
- `ContextBudget` (value object)
- `generate_project_id()` (função)
- `CreateProjectInput`, `CreateProjectOutput` (DTOs)
- `InvalidContextBudgetError` (exception)

**Testes**:
- Unit test: Sucesso (projeto criado corretamente)
- Unit test: Budget inválido (≤ 0) lança exception
- Unit test: Repository.create() é chamado com entity correta
- Unit test: ID gerado está no formato correto

#### 3.2 - GetProjectUseCase [Não Iniciada ⏳]

**Arquivos**:
- `src/application/use_cases/get_project_use_case.py`

**Responsabilidades**:
1. Buscar projeto por ID via repository
2. Se não encontrar, lançar ProjectNotFoundError
3. Retornar DTO

**Dependências**:
- `IProjectRepository`
- `ProjectNotFoundError`
- `GetProjectOutput`

**Testes**:
- Unit test: Sucesso (projeto encontrado)
- Unit test: Projeto não existe lança ProjectNotFoundError
- Unit test: Repository.get_by_id() é chamado com ID correto

#### 3.3 - UpdateProjectUseCase [Não Iniciada ⏳]

**Arquivos**:
- `src/application/use_cases/update_project_use_case.py`

**Responsabilidades**:
1. Buscar projeto por ID
2. Se não encontrar, lançar ProjectNotFoundError
3. Atualizar apenas campos fornecidos (partial update)
4. Persistir via repository
5. Retornar DTO

**Dependências**:
- `IProjectRepository`
- `Project`
- `ContextBudget`
- `ProjectNotFoundError`
- `UpdateProjectInput`, `UpdateProjectOutput`

**Testes**:
- Unit test: Sucesso (campos atualizados)
- Unit test: Partial update (só nome)
- Unit test: Partial update (só description)
- Unit test: Partial update (só budget)
- Unit test: Projeto não existe lança ProjectNotFoundError
- Unit test: Repository.update() é chamado

**MVP**: Não validar se `new_max_tokens < used_tokens` (Phase 2)

#### 3.4 - DeleteProjectUseCase [Não Iniciada ⏳]

**Arquivos**:
- `src/application/use_cases/delete_project_use_case.py`

**Responsabilidades**:
1. Buscar projeto por ID (verificar se existe)
2. Se não encontrar, lançar ProjectNotFoundError
3. Deletar via repository
4. Retorno: void (None)

**Dependências**:
- `IProjectRepository`
- `ProjectNotFoundError`

**Testes**:
- Unit test: Sucesso (projeto deletado)
- Unit test: Projeto não existe lança ProjectNotFoundError
- Unit test: Repository.delete() é chamado com ID correto

**MVP**: Não verificar demands, não fazer cascade (ADR-006)

### Comentários
(Adicionar aprendizados e decisões aqui após completar fase)

---

## FASE 4: Application Layer - Demand Use Cases [Não Iniciada ⏳]

### Descrição
Implementar 5 use cases de Demand (Create, Get, Update, TransitionStatus, Delete).

### Tarefas

#### 4.1 - CreateDemandUseCase [Não Iniciada ⏳]

**Arquivos**:
- `src/application/use_cases/create_demand_use_case.py`

**Responsabilidades**:
1. Validar que projeto existe (buscar via `IProjectRepository`)
2. Gerar ID único
3. Criar entidade Demand (status=DRAFT)
4. Persistir via repository
5. Retornar DTO

**Dependências**:
- `IProjectRepository` (validar projeto existe)
- `IDemandRepository` (persistir demand)
- `Demand` (entity)
- `DemandStatus` (enum - DRAFT)
- `generate_demand_id()`
- `CreateDemandInput`, `CreateDemandOutput`
- `ProjectNotFoundError`

**Testes**:
- Unit test: Sucesso (demand criada com status=DRAFT)
- Unit test: Projeto não existe lança ProjectNotFoundError
- Unit test: Repository.create() é chamado
- Unit test: ID gerado está no formato correto

**MVP**: Demand não tem context_budget próprio (ADR-005)

#### 4.2 - GetDemandUseCase [Não Iniciada ⏳]

**Arquivos**:
- `src/application/use_cases/get_demand_use_case.py`

**Responsabilidades**:
1. Buscar demand por ID
2. Se não encontrar, lançar DemandNotFoundError
3. Retornar DTO

**Dependências**:
- `IDemandRepository`
- `DemandNotFoundError`
- `GetDemandOutput`

**Testes**:
- Unit test: Sucesso (demand encontrada)
- Unit test: Demand não existe lança DemandNotFoundError

#### 4.3 - UpdateDemandUseCase [Não Iniciada ⏳]

**Arquivos**:
- `src/application/use_cases/update_demand_use_case.py`

**Responsabilidades**:
1. Buscar demand por ID
2. Se não encontrar, lançar DemandNotFoundError
3. Atualizar apenas campos fornecidos (title, description)
4. NÃO atualizar status (use TransitionDemandStatusUseCase)
5. Persistir via repository
6. Retornar DTO

**Dependências**:
- `IDemandRepository`
- `Demand`
- `DemandNotFoundError`
- `UpdateDemandInput`, `UpdateDemandOutput`

**Testes**:
- Unit test: Sucesso (campos atualizados)
- Unit test: Partial update (só title)
- Unit test: Partial update (só description)
- Unit test: Demand não existe lança DemandNotFoundError

**Importante**: Status NÃO está no UpdateDemandInput (ADR sobre separação)

#### 4.4 - TransitionDemandStatusUseCase [Não Iniciada ⏳]

**Arquivos**:
- `src/application/use_cases/transition_demand_status_use_case.py`

**Responsabilidades**:
1. Buscar demand por ID
2. Se não encontrar, lançar DemandNotFoundError
3. Validar transição de status (Domain Entity valida)
4. Transicionar para novo status
5. Persistir via repository
6. Retornar DTO

**Dependências**:
- `IDemandRepository`
- `Demand` (usa `demand.transition_to()` method)
- `DemandStatus` (enum)
- `DemandNotFoundError`
- `InvalidStatusTransitionError` (lançada pelo Domain)
- `TransitionDemandStatusInput`, `TransitionDemandStatusOutput`

**Testes**:
- Unit test: Sucesso (DRAFT → SPEC_APPROVED)
- Unit test: Transição inválida lança InvalidStatusTransitionError
- Unit test: Demand não existe lança DemandNotFoundError
- Unit test: Domain method `transition_to()` é chamado

**Validação**: Domain Entity (IAD-6) já valida transições via `DemandStatus.can_transition_to()`

#### 4.5 - DeleteDemandUseCase [Não Iniciada ⏳]

**Arquivos**:
- `src/application/use_cases/delete_demand_use_case.py`

**Responsabilidades**:
1. Buscar demand por ID
2. Se não encontrar, lançar DemandNotFoundError
3. Deletar via repository
4. Retorno: void (None)

**Dependências**:
- `IDemandRepository`
- `DemandNotFoundError`

**Testes**:
- Unit test: Sucesso (demand deletada)
- Unit test: Demand não existe lança DemandNotFoundError
- Unit test: Repository.delete() é chamado

### Comentários
(Adicionar aprendizados e decisões aqui após completar fase)

---

## FASE 5: Testes Unitários [Não Iniciada ⏳]

### Descrição
Escrever testes unitários completos para todos os use cases usando mocks. Target: 95% coverage.

### Tarefas

#### 5.1 - Configurar Fixtures de Testes [Não Iniciada ⏳]

**Arquivos**:
- `tests/unit/application/use_cases/conftest.py`

**Fixtures a Criar**:
```python
@pytest.fixture
def mock_project_repo():
    """Mock de IProjectRepository"""
    return AsyncMock(spec=IProjectRepository)

@pytest.fixture
def mock_demand_repo():
    """Mock de IDemandRepository"""
    return AsyncMock(spec=IDemandRepository)

@pytest.fixture
def sample_project():
    """Projeto de exemplo para testes"""
    return Project(
        id="proj_test123",
        name="Test Project",
        # ...
    )

@pytest.fixture
def sample_demand():
    """Demand de exemplo para testes"""
    return Demand(
        id="dem_test456",
        project_id="proj_test123",
        # ...
    )
```

**Testes**:
- (Fixtures não precisam de testes)

#### 5.2 - Testes de Project Use Cases [Não Iniciada ⏳]

**Arquivos** (4 arquivos):
- `tests/unit/application/use_cases/test_create_project_use_case.py`
- `tests/unit/application/use_cases/test_get_project_use_case.py`
- `tests/unit/application/use_cases/test_update_project_use_case.py`
- `tests/unit/application/use_cases/test_delete_project_use_case.py`

**Cenários de Teste por Use Case**:

**CreateProjectUseCase**:
- ✅ Sucesso: projeto criado
- ✅ Budget inválido (≤ 0): lança InvalidContextBudgetError
- ✅ ID gerado corretamente
- ✅ Repository.create() chamado

**GetProjectUseCase**:
- ✅ Sucesso: projeto encontrado
- ✅ Not found: lança ProjectNotFoundError

**UpdateProjectUseCase**:
- ✅ Sucesso: todos os campos atualizados
- ✅ Partial update: só nome
- ✅ Partial update: só description
- ✅ Partial update: só budget
- ✅ Not found: lança ProjectNotFoundError

**DeleteProjectUseCase**:
- ✅ Sucesso: projeto deletado
- ✅ Not found: lança ProjectNotFoundError

**Total**: ~10 tests

#### 5.3 - Testes de Demand Use Cases [Não Iniciada ⏳]

**Arquivos** (5 arquivos):
- `tests/unit/application/use_cases/test_create_demand_use_case.py`
- `tests/unit/application/use_cases/test_get_demand_use_case.py`
- `tests/unit/application/use_cases/test_update_demand_use_case.py`
- `tests/unit/application/use_cases/test_transition_demand_status_use_case.py`
- `tests/unit/application/use_cases/test_delete_demand_use_case.py`

**Cenários de Teste por Use Case**:

**CreateDemandUseCase**:
- ✅ Sucesso: demand criada
- ✅ Projeto não existe: lança ProjectNotFoundError
- ✅ Status inicial é DRAFT

**GetDemandUseCase**:
- ✅ Sucesso: demand encontrada
- ✅ Not found: lança DemandNotFoundError

**UpdateDemandUseCase**:
- ✅ Sucesso: campos atualizados
- ✅ Partial update: só title
- ✅ Partial update: só description
- ✅ Not found: lança DemandNotFoundError

**TransitionDemandStatusUseCase**:
- ✅ Sucesso: DRAFT → SPEC_APPROVED
- ✅ Transição inválida: lança InvalidStatusTransitionError
- ✅ Not found: lança DemandNotFoundError

**DeleteDemandUseCase**:
- ✅ Sucesso: demand deletada
- ✅ Not found: lança DemandNotFoundError

**Total**: ~12 tests

#### 5.4 - Testes de DTOs [Não Iniciada ⏳]

**Arquivos** (2 arquivos):
- `tests/unit/application/dtos/test_project_dtos.py`
- `tests/unit/application/dtos/test_demand_dtos.py`

**Cenários**:
- ✅ `from_entity()` converte corretamente
- ✅ Timestamps em formato ISO 8601
- ✅ ContextBudget percentage_used calculado
- ✅ DemandStatus enum → string

**Total**: ~6 tests

#### 5.5 - Testes de ID Generation [Não Iniciada ⏳]

**Arquivos**:
- `tests/unit/domain/value_objects/test_entity_id.py`

**Cenários**:
- ✅ generate_project_id() retorna formato correto (`proj_xxxxxxxxxxxx`)
- ✅ generate_demand_id() retorna formato correto (`dem_xxxxxxxxxxxx`)
- ✅ IDs são únicos (gerar 1000x, verificar duplicatas)
- ✅ Tamanho correto (12 chars após prefixo)

**Total**: ~5 tests

#### 5.6 - Rodar Coverage Report [Não Iniciada ⏳]

**Comandos**:
```bash
cd packages/backend
pytest tests/unit/application/use_cases/ \
    --cov=src/application/use_cases \
    --cov=src/application/dtos \
    --cov-report=html \
    --cov-report=term \
    --cov-fail-under=80
```

**Target**:
- **Minimum**: 80% (critério de aceitação)
- **Ideal**: 95%+

**Validações**:
- [ ] Coverage >= 80%
- [ ] Todos os tests passando
- [ ] Nenhum test skipped

### Comentários
(Adicionar aprendizados e decisões aqui após completar fase)

---

## FASE 6: Integration e Cleanup [Não Iniciada ⏳]

### Descrição
Validar integração completa, atualizar exports, e garantir que tudo funciona end-to-end.

### Tarefas

#### 6.1 - Atualizar Exports [Não Iniciada ⏳]

**Arquivos a Atualizar**:
- `src/application/__init__.py`
- `src/application/use_cases/__init__.py`
- `src/application/dtos/__init__.py`
- `src/domain/value_objects/__init__.py`

**Exports a Adicionar**:
```python
# application/__init__.py
from application.use_cases import (
    CreateProjectUseCase,
    GetProjectUseCase,
    # ... todos os 9 use cases
)

from application.dtos import (
    CreateProjectInput,
    ProjectOutput,
    # ... todos os DTOs
)
```

**Testes**:
- Import test: Verificar que todos os exports funcionam
```python
from application import CreateProjectUseCase  # ✅ deve funcionar
from application.dtos import ProjectOutput  # ✅ deve funcionar
```

#### 6.2 - Smoke Tests [Não Iniciada ⏳]

**Comandos**:
```bash
# 1. Rodar TODOS os testes (unit + integration)
pytest packages/backend/tests/

# 2. Verificar que backend inicia sem erros
cd packages/backend
uvicorn src.main:app --reload

# 3. Verificar health check
curl http://localhost:8000/health
```

**Validações**:
- [ ] Todos os testes passando (unit + integration do IAD-7)
- [ ] Backend inicia sem erros
- [ ] Health check responde 200 OK
- [ ] Nenhum import error

#### 6.3 - Documentação [Não Iniciada ⏳]

**Arquivos a Criar/Atualizar**:
- `.claude/sessions/iad-8-use-cases/IMPLEMENTATION.md` (retrospectiva)

**Conteúdo**:
- Decisões tomadas durante implementação
- Problemas encontrados e soluções
- Tempo gasto por fase
- Coverage final
- Próximos passos (IAD-9)

### Comentários
(Adicionar aprendizados e decisões aqui após completar fase)

---

## ✅ Checklist Final

Antes de considerar a feature completa:

### Código
- [ ] Domain Layer completo (exceptions + entity_id)
- [ ] Application Layer completo (DTOs + 9 use cases)
- [ ] Todos os imports funcionando
- [ ] Nenhum `any` (TypeScript strict mode N/A - Python)
- [ ] Type hints em todas as funções

### Testes
- [ ] Unit tests > 80% cobertura (target: 95%)
- [ ] ~33 tests passando (10 Project + 12 Demand + 6 DTOs + 5 ID)
- [ ] Nenhum test skipped ou failing
- [ ] Fixtures compartilhadas em conftest.py

### Clean Architecture
- [ ] Domain não depende de Application ou Infrastructure ✅
- [ ] Application só depende de Domain ✅
- [ ] Use cases dependem de interfaces (IProjectRepository, não MongoProjectRepository) ✅
- [ ] Dependency Rule respeitada ✅

### Validações
- [ ] pytest sem erros
- [ ] coverage report >= 80%
- [ ] Backend inicia sem import errors
- [ ] Health check funciona

### Documentação
- [ ] Todos os use cases com docstrings
- [ ] DTOs com docstrings
- [ ] ADRs criados (já feito no architecture.md)
- [ ] IMPLEMENTATION.md criado

---

## 📊 Ordem de Execução

### Sequencial (DEVE seguir ordem)
1. **FASE 1** (Domain Layer) - Base para tudo
2. **FASE 2** (DTOs) - Contratos
3. **FASE 3** (Project Use Cases) - Funcionalidades core
4. **FASE 4** (Demand Use Cases) - Funcionalidades core
5. **FASE 5** (Testes) - Validação
6. **FASE 6** (Integration) - Finalização

**Justificativa**:
- Domain Layer não tem dependências (pode ser feito primeiro)
- DTOs são contratos (need before use cases)
- Use Cases dependem de DTOs + Domain
- Testes dependem de tudo estar implementado

### Paralelo (PODE fazer junto)
- Dentro de FASE 3: Todos os 4 use cases de Project são independentes
- Dentro de FASE 4: Todos os 5 use cases de Demand são independentes
- Dentro de FASE 5: Tests podem ser escritos em paralelo

**Exemplo**: Pode implementar CreateProjectUseCase e GetProjectUseCase simultaneamente.

---

## 🔄 Status Legend

- ⏳ **Não Iniciada**: Ainda não começou
- ⏰ **Em Progresso**: Trabalhando atualmente
- ✅ **Completada**: Finalizada e testada
- ⚠️ **Bloqueada**: Aguardando dependência

---

## 📈 Estimativa de Tempo

| Fase | Tarefas | Tempo Estimado | Complexidade |
|------|---------|----------------|--------------|
| FASE 1 | Domain (exceptions + IDs) | 30 min | Baixa ✅ |
| FASE 2 | DTOs (Project + Demand) | 45 min | Baixa |
| FASE 3 | Project Use Cases (4) | 90 min | Média |
| FASE 4 | Demand Use Cases (5) | 120 min | Média |
| FASE 5 | Testes Unitários (~33) | 180 min | Alta |
| FASE 6 | Integration & Cleanup | 30 min | Baixa |
| **TOTAL** | | **~8 horas** | |

**Nota**: Estimativa conservadora. Pode ser mais rápido se tudo funcionar no primeiro try.

---

**Criado**: 2025-11-21
**Última Atualização**: 2025-11-21
**Feature Slug**: iad-8-use-cases
**Issue Linear**: IAD-8
**Branch**: `feat/iad-8-use-cases-application-layer`
