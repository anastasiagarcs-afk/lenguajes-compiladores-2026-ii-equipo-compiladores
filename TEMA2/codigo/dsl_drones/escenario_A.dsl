mision patrulla_perimetral:

    # ---------------------------------------------------------------
    # Escenario Operativo A
    # Evasion dinamica de obstaculos y gestion critica de bateria
    # en ruta.
    # ---------------------------------------------------------------

    # Parametros de seguridad
    constante umbral_obstaculo = 3.5m
    constante bateria_critica = 18%
    constante temperatura_maxima = 60°C
    constante ascenso_evasion = 2m
    constante paso_patrulla = 5m
    constante altitud_objetivo = 12m
    constante limite_ciclos = 20

    # Estado de la mision
    variable mision_activa = verdadero
    variable ciclos = 0
    variable evasiones = 0

    # Secuencia de despegue
    armar_motores()
    despegar(altitud_objetivo)
    registrar_evento("mision iniciada")

    # Ciclo principal: se repite mientras la mision este activa
    mientras mision_activa y ciclos < limite_ciclos hacer

        # 1. Gestion critica de bateria
        si leer_bateria() < bateria_critica entonces
            mision_activa = falso
            registrar_evento("bateria critica: se aborta la ruta")
            activar_retorno_base()

        # 2. Proteccion termica del pack LiPo
        sino_si leer_temperatura() > temperatura_maxima entonces
            mision_activa = falso
            registrar_evento("pack sobrecalentado: aterrizaje inmediato")

        # 3. Ruta ordinaria de patrulla
        sino
            mover_a(leer_x() + paso_patrulla, leer_y(), leer_altitud())

            # Evasion: se suspende el avance y se asciende hasta
            # que el obstaculo salga del umbral de seguridad
            mientras distancia_obstaculo() < umbral_obstaculo hacer
                mantener_posicion()
                evasiones = evasiones + 1
                registrar_evento("obstaculo bajo el umbral: ascenso compensatorio")
                despegar(leer_altitud() + ascenso_evasion)
                esperar(1s)
            fin_mientras

            # Reevaluacion: si el obstaculo persiste, se regresa a base
            si distancia_obstaculo() < umbral_obstaculo entonces
                mision_activa = falso
                registrar_evento("obstaculo persistente: retorno a base")
                activar_retorno_base()
            fin_si
        fin_si

        ciclos = ciclos + 1
        esperar(1s)
    fin_mientras

    # Cierre seguro: siempre se aterriza y se desarman los motores
    registrar_evento("mision finalizada")
    aterrizar_seguro()
    desarmar_motores()

fin_mision
