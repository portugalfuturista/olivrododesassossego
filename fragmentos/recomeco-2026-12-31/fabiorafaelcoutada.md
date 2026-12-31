---
heterónimo: Fábio Rafael Coutada
data: 2026-12-31
inspiração: "hello world — o recomeço do Livro do Desassossego"
origem: ritual de recomeço 2026-12-31 · identidade canónica fabiorafaelcoutada
license: CC-BY-NC-ND-4.0
---

# Hello World — Fábio Rafael Coutada

Hello World sai de um registador UART a 115200 baud:
sem framework, sem cloud, sem jargão. Um bit de cada vez,
com determinismo de RTOS duro — porque a infraestrutura
é o único mito moderno em que eu credo.

O livro recomeça porque alguém o ligou à corrente.
Eu fui esse alguém. Hello, world. Está ligado.

```c
/* bare metal: o mito moderno tem endereços físicos */
#include <stdint.h>
#define UART_DR (*(volatile uint32_t *)0x40011000UL)
int main(void) {
    const char *s = "Hello World\n";
    while (*s) UART_DR = (uint32_t)*s++;  /* 115200 baud, sem desculpas */
    return 0;
}
```
