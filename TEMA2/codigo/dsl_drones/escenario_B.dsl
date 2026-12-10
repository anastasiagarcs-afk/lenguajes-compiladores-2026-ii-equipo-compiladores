mision entrega_en_destino:

    # ---------------------------------------------------------------
    # Escenario Operativo B
    # Mision de entrega / respuesta en entorno variable.
    # ---------------------------------------------------------------

    # Punto objetivo y punto de control posterior
    constante destino_x = 120m
    constante destino_y = 80m
    constante altitud_objetivo = 15m
    constante control_x = 40m
    constante control_y = 140m

    # Umbrales de seguridad
    constante bateria_minima_despegue = 60%
    constante despeje_minimo = 4m
    constante umbral_obstaculo = 3.5m
    constante margen_energetico = 22%
    constante intentos_maximos = 3

    # Estado de la mision
    variable listo_para_despegar = verdadero
    variable motores_armados = falso
    variable entrega_realizada = falso
    variable en_punto_espera = falso
    variable intentos = 0

    # ---------------------------------------------------------------
    # 1. Evaluacion de condiciones iniciales en tierra
    # ---------------------------------------------------------------
    si leer_bateria() < bateria_minima_despegue entonces
        listo_para_despegar = falso
        registrar_evento("bateria insuficiente para despegar")
    fin_si

    si distancia_obstaculo() < despeje_minimo entonces
        listo_para_despegar = falso
        registrar_evento("despeje insuficiente en zona de despegue")
    fin_si

    # ---------------------------------------------------------------
    # 2. Despegue y traslado al punto objetivo
    # ---------------------------------------------------------------
    si listo_para_despegar entonces
        armar_motores()
        motores_armados = verdadero
        despegar(altitud_objetivo)
        registrar_evento("despegue autorizado")

        girar_a(0)
        mover_a(destino_x, destino_y, altitud_objetivo)
        esperar(2s)

        # -----------------------------------------------------------
        # 3. Aproximacion: verificacion de proximidad y estabilidad
        # -----------------------------------------------------------
        mientras no entrega_realizada y intentos < intentos_maximos hacer
            intentos = intentos + 1

            si distancia_obstaculo() < umbral_obstaculo entonces
                en_punto_espera = verdadero
                registrar_evento("ruta bloqueada: regreso al punto de espera")
                activar_retorno_base()
                esperar(3s)

            sino_si leer_bateria() < margen_energetico entonces
                en_punto_espera = verdadero
                registrar_evento("margen energetico insuficiente")
                intentos = intentos_maximos

            sino
                si leer_altitud() >= altitud_objetivo y leer_velocidad() < 2m/s entonces
                    liberar_carga()
                    entrega_realizada = verdadero
                    registrar_evento("carga liberada en el destino")
                    mover_a(control_x, control_y, altitud_objetivo)
                    registrar_evento("avanzando al siguiente punto de control")
                fin_si
            fin_si
        fin_mientras

        si entrega_realizada entonces
            registrar_evento("entrega completada")
        sino
            registrar_evento("entrega abortada: plan alternativo")
        fin_si

        si en_punto_espera entonces
            registrar_evento("la mision finalizo en el punto de espera")
        fin_si
    fin_si

    # ---------------------------------------------------------------
    # 4. Cierre: nunca se dejan los motores armados
    # ---------------------------------------------------------------
    si motores_armados entonces
        registrar_evento("aterrizaje en zona segura")
        aterrizar_seguro()
        desarmar_motores()
        motores_armados = falso
    fin_si

fin_mision
