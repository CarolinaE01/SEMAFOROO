# main.py -- put your code here!
from machine import Pin, mem32, ADC, TouchPad
from time import sleep, sleep_ms

modo = False
peatonal = 0

m = const(0x03FF44004) 

# POTENCIOMETRO
potenciometro = ADC(Pin(35))
potenciometro.atten(ADC.ATTN_11DB)
potenciometro.width(ADC.WIDTH_12BIT)
        
# BUZZER
led = Pin(12, Pin.OUT)
tecla = TouchPad(Pin(32))
buzzer = Pin(27, Pin.OUT)
vecpinout = [19, 21, 22, 23, 12, 2, 4, 13, 15, 18, 25, 26, 14, 5, 16, 17]
for i in range(0, 16):
    Pin(vecpinout[i], Pin.OUT)
    
# MODO
def cambiar(pin):
    global modo 
    modo = not modo
    print(modo)
    sleep(0.3)
    
pinterruptor = Pin(33, Pin.IN, Pin.PULL_DOWN)
pinterruptor.irq(trigger = Pin.IRQ_RISING, handler = cambiar)
    
# PEATONAL
def ppeatonal(pin):
    global peatonal
    print("ok")
    peatonal = 1
    
ppulsa = Pin(34, Pin.IN, Pin.PULL_UP)
ppulsa.irq(trigger=Pin.IRQ_RISING, handler=ppeatonal)   
   
# PULSO CARDIACO 
def cardiaco():
    valor = tecla.read()
    print("TouchPad valor:", valor )
    if valor is not None and valor < 200:
        led.on()
        buzzer.on()
        mem32[m] = 0b1000000000000001000000000000
        sleep(0.5)
        led.off()
        buzzer.off()
    else:
        led.off()
        buzzer.off()
    sleep(0.1)

# SEMAFORO 
def semaforo():
    global peatonal
    valor_adc = potenciometro.read() #Leemos pin, valor del potenciometro
    print("Valor:", valor_adc)
    
    mem32[m] = 0b100010000011011000000000000 #26, 22, 16, 13, 12, 15
    sleep_ms(1000) #1 de la cedula 
        
    # parpadea verde vehicular A
    for i in range(0, 4):
        mem32[m] = 0b100010000011011000000000000 #26, 22, 13, 12, 16, 15
        sleep_ms(500)
        mem32[m] = 0b100000000011011000000000000 #26, 13, 12, 16, 15 
        sleep_ms(500)
    
    mem32[m] = 0b100001000011011000000000000 #26, 21, 13, 12, 16, 15
    sleep_ms(3000)
    #if peatonal == 1:
    mem32[m] = 0b110000010010011000000000000 #13, 25, 26, 12, 16, 19
    sleep_ms(8000 + valor_adc)
    #if peatonal == 1:
        
    # parpadeo verde vehicular B
    for i in range(0, 4):
        mem32[m] = 0b110000010010011000000000000 #26, 19, 12, 13, 16, 25
        sleep_ms(500)
        mem32[m] = 0b110000010010001000000000000 #26, 19, 12, 16, 25
        sleep_ms(500)
            
    mem32[m] = 0b110000010010001000000010000 #26,25 , 19, 16, 12, 4 
    sleep_ms(3000) #44s
    mem32[m] = 0b010000010010001000000100100 #5,25 , 19, 16, 12, 2
    sleep_ms(1000 + valor_adc) #45s
    mem32[m] = 0b010000010010001000000100100 #5,25,19,16,12, 2
    sleep_ms(14000 + valor_adc)
    mem32[m] = 0b010000010010001000000100100 #19, 2, 5, 25, 16, 12  
    sleep_ms(6000 + valor_adc) #65s
        
    # Parpadeo del verde vehicular C y D 
    for i in range(0, 4):  
        mem32[m] = 0b010000010010001000000100100 #5, 19, 2, 12, 16, 25
        sleep_ms(500)
        mem32[m] = 0b000000010010001000000000100 #19, 2, 12, 16
        sleep_ms(500)
            
    mem32[m] = 0b000000011010101000000000100 #18, 12, 16, 2, 19, 14
    sleep_ms(3000) #68s
    """
    mem32[m] = 0b100100010101000000000000100 #26, 23, 19, 2, 17, 15
    sleep_ms(9000 + valor_adc)
    
    # parpadeo del verde peatonal 1-2
    for i in range(0, 7):
        mem32[m] = 0b100100010101000000000000100 #26, 23, 19, 2, 15, 17
        sleep_ms(500)
        mem32[m] = 0b100000010001000000000000100 #26, 19, 2, 15
        sleep_ms(500)
        """
    
    mem32[m] = 0b100000010011001000000000100 #R-semafor 26, 19, 16, 15, 12, 2 
    sleep_ms(10000 + valor_adc) #90
    
    
# MODO PEATONAL 
def modo_peatonal():
    global peatonal
    mem32[m] = 0b100100010101000000000000100 # Vehicular rojo, peatonal verde
    sleep_ms(9000)
    for i in range(0, 7):
        mem32[m] = 0b100100010101000000000000100 # Peatonal verde parpadea
        sleep_ms(500)
        mem32[m] = 0b100000010001000000000000100 # Peatonal verde apagado
        sleep_ms(500)
    peatonal = 0  # Regresa al modo normal

while True:
    #buzzer.off()
    print(modo)
    if modo == False:
        if peatonal == 1:
            print("peatonal")
            modo_peatonal()
        else:
            print("ve")
            semaforo()
    elif modo == True:
        cardiaco()
        print("entre")