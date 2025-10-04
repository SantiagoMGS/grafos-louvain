from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List, Dict, Tuple

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Person:
    id: str
    nombre: str
    rol: str  # 'estudiante' o 'profesor'
    carrera: str
    intereses: List[str]


DEFAULT_INTERESES = [
    "IA",
    "ML",
    "Datos",
    "Redes",
    "Seguridad",
    "Software",
    "Robótica",
    "Optimización",
    "Matemáticas",
    "Electrónica",
    "Salud",
    "Educación",
    "Energía",
]

DEFAULT_CARRERAS = [
    "Ingeniería de Sistemas",
    "Ingeniería Electrónica",
    "Ingeniería Industrial",
    "Matemáticas",
    "Estadística",
    "Ciencia de Datos",
    "Administración",
    "Biomedicina",
]


def set_seed(seed: int = 42) -> None:
    random.seed(seed)
    np.random.seed(seed)


def generar_personas(
    n_estudiantes: int = 60,
    n_profesores: int = 20,
    carreras: List[str] | None = None,
    intereses_catalogo: List[str] | None = None,
) -> List[Person]:
    carreras = carreras or DEFAULT_CARRERAS
    intereses_catalogo = intereses_catalogo or DEFAULT_INTERESES

    personas: List[Person] = []

    # Profesores
    for i in range(n_profesores):
        num_intereses = random.randint(2, 5)
        intereses = random.sample(intereses_catalogo, num_intereses)
        carrera = random.choice(carreras)
        personas.append(
            Person(
                id=f"P{i+1}",
                nombre=f"Prof.{i+1}",
                rol="profesor",
                carrera=carrera,
                intereses=intereses,
            )
        )

    # Estudiantes
    for j in range(n_estudiantes):
        num_intereses = random.randint(1, 4)
        intereses = random.sample(intereses_catalogo, num_intereses)
        carrera = random.choice(carreras)
        personas.append(
            Person(
                id=f"E{j+1}",
                nombre=f"Est.{j+1}",
                rol="estudiante",
                carrera=carrera,
                intereses=intereses,
            )
        )

    return personas


def _afinidad_intereses(a: List[str], b: List[str]) -> float:
    sa, sb = set(a), set(b)
    if not sa and not sb:
        return 0.0
    inter = len(sa & sb)
    union = len(sa | sb)
    return inter / union if union else 0.0


def generar_colaboraciones(
    personas: List[Person],
    densidad: float = 0.08,
    p_prof_est: float = 0.60,
    p_intra_carrera: float = 0.55,
) -> List[Tuple[str, str, Dict[str, float]]]:
    """Genera aristas no dirigidas con atributos.

    - peso: intensidad/frecuencia de colaboración (1-10)
    - afinidad: similitud de intereses (0-1)
    """
    if not 0 <= densidad <= 1:
        raise ValueError("densidad debe estar en [0,1]")

    ids = [p.id for p in personas]
    id_to_persona = {p.id: p for p in personas}

    edges: List[Tuple[str, str, Dict[str, float]]] = []

    # Probabilidad base de unión dependiendo del tipo de par
    def prob_base(u: Person, v: Person) -> float:
        if {u.rol, v.rol} == {"profesor", "estudiante"}:
            base = p_prof_est
        elif u.rol == v.rol == "profesor":
            base = 0.35
        else:  # estudiante-estudiante
            base = 0.25
        if u.carrera == v.carrera:
            base = base * (1.0 + 0.5 * p_intra_carrera)
        return min(1.0, base)

    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            u = id_to_persona[ids[i]]
            v = id_to_persona[ids[j]]
            afinidad = _afinidad_intereses(u.intereses, v.intereses)
            p_edge = densidad * (0.5 + 0.5 * afinidad) * prob_base(u, v)
            if random.random() < p_edge:
                peso = float(np.clip(np.random.normal(loc=5 + 3 * afinidad, scale=2), 1, 10))
                edges.append((u.id, v.id, {"peso": peso, "afinidad": float(afinidad)}))

    return edges


def a_dataframes(
    personas: List[Person],
    edges: List[Tuple[str, str, Dict[str, float]]],
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    nodos = pd.DataFrame(
        [
            {
                "id": p.id,
                "nombre": p.nombre,
                "rol": p.rol,
                "carrera": p.carrera,
                "intereses": ", ".join(p.intereses),
            }
            for p in personas
        ]
    )

    aristas = pd.DataFrame(
        [
            {"u": u, "v": v, **attrs}
            for (u, v, attrs) in edges
        ]
    )

    return nodos, aristas


if __name__ == "__main__":
    set_seed(42)
    personas = generar_personas()
    edges = generar_colaboraciones(personas)
    nodos_df, aristas_df = a_dataframes(personas, edges)
    print(nodos_df.head())
    print(aristas_df.head())
