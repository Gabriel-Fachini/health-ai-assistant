## Plano: Transformação do Health AI Assistant em Portfólio Profissional

O projeto possui uma base sólida com boa separação de responsabilidades e UI terminal bem polida. Porém, há lacunas críticas em confiabilidade LLM (sem retry, sem validação de dados, sem structured outputs), ausência de testes automatizados e CI/CD. A estratégia é evoluir a arquitetura atual com bibliotecas especializadas (**LiteLLM + Pydantic + Tenacity**) ao invés de migrar para LangChain, demonstrando domínio técnico mais profundo e arquitetura provider-agnostic.

---

### Stack de Bibliotecas

| Biblioteca | Propósito |
|------------|-----------|
| **LiteLLM** | Interface unificada para múltiplos providers (OpenAI, Anthropic, Google, Ollama, etc.) |
| **Pydantic** | Validação de dados e modelos tipados |
| **Tenacity** | Retry com backoff exponencial para resiliência |
| **Pytest** | Testes automatizados |
| **Ruff** | Linting e formatação |
| **Mypy** | Type checking estático |

---

### Etapas

#### Fase 1: Fundação e Confiabilidade

1. **Adicionar Pydantic para validação de dados**
   - Refatorar `models.py` substituindo a classe `Patient` por um `BaseModel` com validadores
   - Usar Pydantic para validar argumentos de function calls em `main.py`
   - Adicionar validadores customizados (datas, nomes, telefones)

2. **Implementar retry com backoff exponencial**
   - Adicionar `tenacity` com decorator `@retry`
   - Configurar `stop_after_attempt(3)` e `wait_exponential(multiplier=1, max=10)`
   - Tratar erros específicos: rate limiting (429), erros de servidor (5xx), timeout de rede
   - **Nota**: Zero delay adicional em operação normal — retry só atua quando há falha

3. **Migrar para LiteLLM (provider-agnostic)**
   - Substituir chamadas diretas ao OpenAI SDK por LiteLLM
   - Configurar fallback entre providers (ex: OpenAI → Anthropic)
   - Manter compatibilidade com function calling
   - Permitir configuração de provider via variável de ambiente

#### Fase 2: Robustez e Controle

4. **Implementar state machine para controle de fluxo**
   - Criar `Enum ConversationStage` em `session.py`:
     - `GREETING` → `PATIENT_INFO` → `INSURANCE` → `ADDRESS` → `SCHEDULING` → `CONFIRMATION`
   - Validar programaticamente que cada etapa foi completada antes de avançar
   - Adicionar guardrails para prevenir que o LLM pule etapas
   - Reduzir dependência do LLM seguir o system prompt corretamente

5. **Adicionar structured outputs**
   - Usar Pydantic models para definir schemas de resposta esperados
   - Implementar validação automática de argumentos de function calls
   - Tratar graciosamente respostas malformadas do LLM

#### Fase 3: Qualidade e CI/CD

6. **Adicionar testes automatizados com pytest**
   - Criar pasta `tests/` com estrutura organizada
   - Testes unitários para handlers em `functions/patient_handlers.py`
   - Mocks das APIs externas (LiteLLM, Google Maps)
   - Testes de validação dos modelos Pydantic
   - Testes de transições da state machine

7. **Configurar CI/CD profissional**
   - GitHub Actions (`.github/workflows/ci.yml`):
     - Linting com Ruff
     - Type checking com Mypy
     - Execução de testes com Pytest
     - Coverage report
   - Pre-commit hooks para formatação automática

#### Fase 4: Polimento Final

8. **Corrigir erros de tipo existentes**
   - Corrigir `ui.py` (atributo `addresses`)
   - Corrigir `google_maps_lib.py` (tipo de retorno)
   - Garantir 100% de conformidade com Mypy

9. **Aprimorar documentação (README.md)**
   - Adicionar badges (CI status, coverage, Python version, license)
   - Criar diagrama de arquitetura (Mermaid)
   - Gravar GIFs de demonstração do fluxo
   - Seção de "Tech Stack" destacando decisões arquiteturais
   - Instruções claras de setup e execução

---

### Decisões Arquiteturais

| Decisão | Justificativa |
|---------|---------------|
| **LiteLLM** ao invés de OpenAI SDK direto | Provider-agnostic, permite trocar/fallback entre providers sem reescrever código |
| **Não usar LangChain** | Abstração excessiva para o escopo do projeto; implementação manual demonstra maior domínio técnico |
| **State machine manual** | Mais controle e transparência que LangGraph; código mais legível |
| **Tenacity** para retry | Leve, flexível, padrão de mercado para resiliência |

---

### Ordem de Implementação

```
[1] Pydantic ──► [2] Tenacity ──► [3] LiteLLM ──► [4] State Machine
                                                         │
[9] README ◄── [8] Fix Types ◄── [7] CI/CD ◄── [6] Tests ◄── [5] Structured Outputs
```

---

### Critérios de Sucesso

- [ ] Aplicação resiliente a falhas temporárias de API
- [ ] Validação robusta de todos os dados de entrada
- [ ] Suporte a múltiplos providers de LLM
- [ ] Fluxo de conversação controlado por state machine
- [ ] Cobertura de testes > 80%
- [ ] CI/CD funcional com todas as verificações passando
- [ ] README profissional com documentação visual
