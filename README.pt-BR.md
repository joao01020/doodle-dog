
# Doodle Dog

<p align="center">
  <a href="README.md">English</a> |
  <strong>Português (Brasil)</strong>
</p>

Um personagem interativo experimental que conecta o mundo digital ao hardware físico.

Doodle Dog é um cachorro 2D minimalista, animado proceduralmente, que vive na tela do computador, interage com seu ambiente, expressa emoções e se comunica com dispositivos eletrônicos reais.

## Demonstração do personagem

<p align="center">
  <img src="docs/images/dog-preview.png" alt="Doodle Dog explorando" width="48%">
  <img src="docs/images/dog-barking.png" alt="Doodle Dog latindo" width="48%">
</p>

<p align="center">
  Explorando o ambiente e expressando emoções.
</p>

## Visão geral

O projeto explora a relação entre animação, software, eletrônica e narrativa interativa.

Em vez de ser apenas uma animação convencional, Doodle Dog pode interagir com hardware físico por meio de um ESP32, criando uma conexão entre ações virtuais e acontecimentos no mundo real.

## Funcionalidades

### Personagem

- Animação 2D procedural.
- Estilo visual minimalista, inspirado em desenhos feitos à mão.
- Caminhada e movimentos corporais dinâmicos.
- Curiosidade, irritação, impaciência e felicidade.
- Interação com botão virtual.
- Latidos animados e expressões faciais.
- Animações de alimentação, descanso e sono.

### Ambiente interativo

- Cursor virtual animado.
- Tigela de comida interativa.
- Embalagem de ração animada.
- Simulação de partículas de alimento.
- Sequência completa de alimentação.
- Remoção automática da tigela.

### Integração com hardware

- Suporte ao ESP32-S3.
- Comunicação serial USB bidirecional.
- LED físico sincronizado com interações virtuais.
- Botão físico para iniciar a alimentação.
- Tratamento de debounce do botão físico.
- Reconexão serial automática.
- Funcionamento independente sem hardware conectado.

### Sistema sonoro

- Sistema dedicado de gerenciamento de áudio.
- Efeitos sonoros de caminhada.
- Latidos sincronizados com a animação.
- Efeitos sonoros do botão virtual.
- Sons de ração e mastigação.
- Efeitos sonoros de sono e ronco.
- Controle individual de volume.
- Canal de áudio dedicado para evitar sobreposição de latidos.

## Como funciona

O cachorro explora seu ambiente e encontra um botão virtual.

Quando o cachorro pressiona o botão, um comando é enviado ao ESP32, ativando um LED físico.

Caso não receba comida, o cachorro fica impaciente, pressiona repetidamente o botão e começa a latir.

Quando um botão físico conectado ao ESP32 é pressionado, a sequência de alimentação é iniciada.

Um cursor virtual traz uma tigela e despeja ração. O cachorro come, fica feliz e, posteriormente, adormece.

## Arquitetura

```text
+---------------------------+
|        Doodle Dog         |
|      Python / Pygame      |
|                           |
|   Máquina de Estados      |
|   Sistema de Animação     |
|   Ambiente Interativo     |
|   Gerenciador de Áudio     |
+-------------+-------------+
              |
     Protocolo Serial USB
              |
+-------------+-------------+
|         ESP32-S3          |
|       C++ / Arduino       |
|                           |
|   Controlador de LED      |
|   Controlador de Botão    |
|   Protocolo Serial        |
+-------------+-------------+
              |
       Hardware Físico
```

## Tecnologias

| Tecnologia | Finalidade |
|------------|------------|
| Python | Desenvolvimento da aplicação |
| Pygame | Renderização, animação e áudio |
| PySerial | Comunicação serial USB |
| C++ | Firmware embarcado |
| Arduino Framework | Abstração de hardware |
| PlatformIO | Desenvolvimento do firmware |
| ESP32-S3 | Interação física |

## Estrutura do projeto

```text
doodle-dog/
├── assets/
│   ├── sprites/
│   └── sounds/
├── docs/
│   └── images/
├── src/
│   ├── animation/
│   ├── audio/
│   ├── character/
│   ├── communication/
│   ├── environment/
│   └── main.py
├── firmware/
│   ├── include/
│   │   ├── communication/
│   │   ├── config/
│   │   └── hardware/
│   ├── src/
│   │   ├── communication/
│   │   ├── hardware/
│   │   └── main.cpp
│   └── platformio.ini
├── tests/
├── requirements.txt
├── .gitignore
├── README.md
└── README.pt-BR.md
```

## Primeiros passos

### Requisitos

- Python 3
- Pygame
- PySerial
- Git

Para integração com hardware físico:

- PlatformIO
- ESP32-S3 Super Mini
- LED
- Resistor de 330 ohms
- Botão de pressão
- Cabo USB de dados
- Jumpers
- Protoboard

### Clonar o repositório

```bash
git clone https://github.com/joao01020/doodle-dog.git

cd doodle-dog
```

### Criar um ambiente virtual

```bash
python3 -m venv .venv
```

Ativar o ambiente no Linux ou macOS:

```bash
source .venv/bin/activate
```

No Windows, utilizando PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Instalar as dependências

```bash
pip install -r requirements.txt
```

### Executar a aplicação

```bash
python src/main.py
```

A aplicação pode funcionar sem um ESP32 conectado.

## Controles

| Controle | Ação |
|----------|------|
| F | Iniciar a alimentação quando disponível |
| R | Reiniciar a animação |
| ESC | Encerrar a aplicação |
| Botão físico | Iniciar a alimentação quando disponível |

## Configuração do hardware

A configuração atual utiliza um ESP32-S3 Super Mini.

### Configuração dos pinos

| Componente | GPIO | Configuração |
|------------|------|--------------|
| LED | GPIO 2 | Saída digital |
| Botão | GPIO 11 | Pull-up interno |

### Conexões

```text
ESP32-S3

GPIO 2 ---- 330Ω ---- LED ---- GND

GPIO 11 ---- Botão ---- GND
```

O LED é acionado em nível lógico HIGH.

O botão é acionado em nível lógico LOW e utiliza o resistor pull-up interno.

### Enviar o firmware

Acesse o diretório do firmware:

```bash
cd firmware
```

Compile o firmware:

```bash
pio run
```

Envie o firmware para o ESP32:

```bash
pio run --target upload
```

Conecte o ESP32 ao computador e execute a aplicação Python.

A configuração serial padrão é:

```text
Porta: /dev/ttyACM0
Taxa de transmissão: 115200
```

A porta serial pode precisar ser ajustada dependendo do sistema operacional e do hardware utilizado.

Feche qualquer monitor serial ativo antes de executar a aplicação.

## Protocolo de comunicação serial

Doodle Dog utiliza um protocolo de comunicação serial simples, delimitado por quebras de linha.

### Aplicação para ESP32

| Comando | Descrição |
|---------|-----------|
| LED_ON | Acender o LED físico |
| LED_OFF | Apagar o LED físico |
| PING | Verificar a comunicação |
| STATUS | Solicitar o estado do LED |

### ESP32 para aplicação

| Mensagem | Descrição |
|----------|-----------|
| READY | Inicialização do dispositivo concluída |
| FEED | Botão físico pressionado |
| OK:LED_ON | Confirmação de ativação do LED |
| OK:LED_OFF | Confirmação de desativação do LED |
| PONG | Resposta ao comando PING |
| STATUS:LED_ON | LED está aceso |
| STATUS:LED_OFF | LED está apagado |
| ERROR:UNKNOWN_COMMAND | Comando inválido recebido |

## Máquina de estados do personagem

O comportamento do personagem é controlado por uma máquina de estados.

```mermaid
stateDiagram-v2
    [*] --> WALKING
    WALKING --> CURIOUS
    CURIOUS --> CLIMBING
    CLIMBING --> PRESSING
    PRESSING --> WAITING
    WAITING --> PRESSING
    WAITING --> IMPATIENT
    IMPATIENT --> ANGRY
    ANGRY --> IMPATIENT

    PRESSING --> WATCHING
    WAITING --> WATCHING
    ANGRY --> WATCHING
    IMPATIENT --> WATCHING

    WATCHING --> DESCENDING
    DESCENDING --> APPROACHING_BOWL
    APPROACHING_BOWL --> EATING
    EATING --> HAPPY
    HAPPY --> WALKING_TO_REST
    WALKING_TO_REST --> LYING_DOWN
    LYING_DOWN --> SLEEPING
```

## Sistema de áudio

O sistema de áudio sincroniza efeitos sonoros com os estados do personagem e os eventos do ambiente.

Os arquivos de áudio estão armazenados em:

```text
assets/sounds/
```

O gerenciador de áudio oferece:

- Pré-carregamento de áudio.
- Configuração individual de volume.
- Reprodução contínua de sons.
- Efeitos sonoros orientados a eventos.
- Sincronização dos latidos com a animação.
- Canal de áudio dedicado para latidos.
- Funcionamento mesmo quando o áudio está indisponível.

## Filosofia do projeto

Doodle Dog é desenvolvido com base em três princípios:

- **Simplicidade:** personagens expressivos sem gráficos complexos.
- **Interatividade:** conexões significativas entre software e hardware.
- **Criatividade:** explorar novas maneiras de contar histórias por meio da programação e da eletrônica.

O objetivo é criar um pequeno personagem digital capaz de interagir com o mundo físico por meio de experimentos cada vez mais criativos.

## Roadmap

- [x] Animação procedural do personagem
- [x] Máquina de estados
- [x] Interação com botão virtual
- [x] Sistema de alimentação
- [x] Integração com ESP32-S3
- [x] Comunicação serial bidirecional
- [x] Sistema de gerenciamento de áudio
- [x] Sincronização dos latidos
- [ ] Aprimoramento das expressões do personagem
- [ ] Integração com servomotor
- [ ] Experimento de dispensador físico de alimentos
- [ ] Novos objetos interativos
- [ ] Expansão dos comportamentos do personagem
- [ ] Testes automatizados
- [ ] Melhorias multiplataforma
- [ ] Novos episódios interativos

## Estado do projeto

Doodle Dog é atualmente um projeto experimental e está em desenvolvimento ativo.

Novas funcionalidades, comportamentos, integrações com hardware e experiências interativas serão introduzidos progressivamente.

## Como contribuir

Contribuições, sugestões, relatos de problemas e ideias experimentais são bem-vindos.

1. Faça um fork do repositório.
2. Crie uma branch para sua funcionalidade.
3. Implemente suas alterações.
4. Registre suas alterações com um commit.
5. Abra um pull request.

Você também pode abrir uma issue para discutir novas ideias ou melhorias.

## Créditos de áudio

Efeitos sonoros de terceiros estão sujeitos às suas respectivas licenças.

As fontes dos áudios e suas atribuições devem ser documentadas quando necessário.

## Autor

Criado por [João Vitor](https://github.com/joao01020).

Um experimento independente de programação, eletrônica, animação e narrativa interativa.

---

Um pequeno cachorro digital explorando o mundo físico.

## Licença

O código-fonte é licenciado sob a [Licença MIT](LICENSE).

Os arquivos de áudio de terceiros estão sujeitos às suas respectivas licenças.
