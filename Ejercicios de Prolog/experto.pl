% ============================================================
% experto.pl  - Sistema Experto de Diagnostico Medico
% Motor de inferencia en Prolog
% Universidad de Montemorelos - Paradigmas de Programacion
% ============================================================

% --- Base de conocimiento: sintomas por enfermedad ---
sintoma(gripe,      fiebre).
sintoma(gripe,      tos).
sintoma(gripe,      dolor_cabeza).
sintoma(gripe,      cuerpo_cortado).

sintoma(alergia,    estornudos).
sintoma(alergia,    picazon_ojos).
sintoma(alergia,    congestion_nasal).

sintoma(resfriado,  congestion_nasal).
sintoma(resfriado,  tos).
sintoma(resfriado,  estornudos).
sintoma(resfriado,  garganta_irritada).

sintoma(covid,      fiebre).
sintoma(covid,      tos).
sintoma(covid,      perdida_olfato).
sintoma(covid,      dificultad_respirar).

% --- Medicamentos recomendados ---
medicamento(gripe,     'Paracetamol e Ibuprofeno').
medicamento(alergia,   'Antihistaminico (Loratadina)').
medicamento(resfriado, 'Descongestionante y Vitamina C').
medicamento(covid,     'Consultar medico urgente - posible aislamiento').

% --- Lista de enfermedades conocidas ---
enfermedad(gripe).
enfermedad(alergia).
enfermedad(resfriado).
enfermedad(covid).

% --- Sintomas del paciente (se agregan dinamicamente desde Python) ---
:- dynamic tiene_sintoma/1.

% --- Regla principal de diagnostico ---
% Busca una enfermedad cuyos sintomas coincidan con los del paciente
diagnostico(Enfermedad, Medicamento) :-
    enfermedad(Enfermedad),
    findall(S, sintoma(Enfermedad, S), Sintomas),
    Sintomas \= [],
    include(tiene_sintoma, Sintomas, Coincidencias),
    length(Coincidencias, Encontrados),
    Encontrados >= 2,                     % al menos 2 sintomas coinciden
    medicamento(Enfermedad, Medicamento).
