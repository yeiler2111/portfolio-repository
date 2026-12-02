# Portafolio de Yeiler Simon

Sitio personal bilingüe (español e inglés) con casos de estudio, proyectos y hojas de vida.
Vue 3, TypeScript y Tailwind CSS, con piezas 3D propias modeladas por código.

**[Ver el sitio](https://portfolio-yeiler.netlify.app/)** ·
[LinkedIn](https://www.linkedin.com/in/yeiler-andres-simons-romero-86b578261/)

> **In short:** bilingual personal site built with Vue 3, TypeScript and Tailwind. The 3D pieces are
> modelled in Python, rendered with Blender Cycles on a temporary AWS GPU and shipped as animated
> AVIF, so the page needs no WebGL or animation library.

| El logo se arma | Una petición cruza las capas |
| --- | --- |
| ![Hero con el cubo del logo](assets-source/readme/hero-cubo.webp) | ![Hero con la petición en la nube](assets-source/readme/hero-peticion.webp) |

## Cómo está hecho

```mermaid
flowchart LR
  subgraph Contenido
    D[src/data] --> C[Componentes Vue]
    I[src/i18n] --> C
  end
  subgraph Piezas 3D
    P[scene.py] --> G[Blender Cycles<br/>GPU spot en AWS] --> O[optimize.py] --> A[WebP + AVIF]
  end
  subgraph Hojas de vida
    V[cv_data.py] --> B[build_cv.py] --> F[PDF]
  end
  C --> N[Netlify]
  A --> N
  F --> N
```

| Carpeta | Qué contiene |
| --- | --- |
| `src/data` | Todo el contenido: perfil, casos, proyectos, experiencia |
| `src/i18n` | Textos de interfaz en los dos idiomas y la función `t()` |
| `src/components` | `home` (secciones), `shared` (cabecera, pie, logo), `ui` (piezas reutilizables) |
| `src/directives` | `v-reveal` (aparición al bajar) y `v-spotlight` (luz que sigue al cursor) |
| `assets-source` | Fuentes de imágenes, piezas 3D, hojas de vida e imagen para compartir |

## Decisiones técnicas

- **3D renderizado, no en vivo.** Un motor WebGL habría que descargarlo y ejecutarlo en cada
  teléfono. Aquí el navegador solo reproduce una imagen animada.
- **La animación nunca bloquea la carga.** [`PieceLoop.vue`](src/components/ui/PieceLoop.vue) pinta
  una imagen fija y pide el bucle cuando la página ya cargó y la pieza está cerca de la pantalla. Con
  movimiento reducido, ahorro de datos o sin soporte AVIF, se queda la imagen fija.
- **Etiquetas a compás.** En el hero, cada capa se ilumina cuando la petición pasa por ella. El
  bucle y el CSS arrancan juntos, y se reinician al volver a la sección.
- **Piezas que se arman al llegar.** Cada caso entra con un clip corto que termina justo donde empieza
  su bucle. En "Sobre mí", la foto se vuelve un muro 3D y regresa: el primer cuadro y el último
  coinciden con la imagen de debajo.
- **AVIF en vez de WebP animado.** El mismo bucle pesaba unas siete veces más en WebP.
- **i18n propia.** Dos idiomas y textos tipados como `Localized` no justifican una dependencia:
  si falta una traducción, TypeScript no compila.
- **GPU desechable.** El script lanza una instancia spot sin credenciales, abre SSH solo a una IP y
  la programa para destruirse a los 120 minutos.

## Desarrollo

Requiere Node y pnpm.

```sh
pnpm install
pnpm serve    # desarrollo
pnpm lint
pnpm build    # genera dist/
```

Netlify publica cada cambio de `main` con `pnpm build` ([`netlify.toml`](netlify.toml)).

Para regenerar imágenes, piezas 3D o hojas de vida, ver
[`assets-source/README.md`](assets-source/README.md).
