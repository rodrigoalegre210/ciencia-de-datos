import datetime

def fibonacci(n):

    fib_sequence = [0, 1]
    while len(fib_sequence) < n:
        fib_sequence.append(fib_sequence[-1] + fib_sequence[-2])
    
    return fib_sequence[:n]

def main():
    # Obtener fecha y hora actual
    ahora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"Fecha y hora actual: {ahora}")

    # Calcular e imprimir los primeros 8 números de Fibonacci
    primeros_8 = fibonacci(8)
    print(f"Primeros 8 números de Fibonacci: {primeros_8}")

if __name__ == "__main__":
    main()