class Body:
    def __init__(self, mass, heat_capacity, temperature):
        if mass <= 0:
            raise ValueError("Mass must be strictly greater than 0.")

        if heat_capacity <= 0:
            raise ValueError("Heat capacity must be strictly greater than 0.")
        
        if temperature < 0:
            raise ValueError("Temperature cannot be negative.")
            
        self.mass = mass
        self.heat_capacity = heat_capacity
        self.temperature = temperature

    def add_heat(self, dq):
        dT = dq / (self.mass * self.heat_capacity)
        
        self.temperature = max(0.0, self.temperature + dT)
        return self.temperature


if __name__ == "__main__":
    print("Running Body class tests...")
    
    test_body = Body(mass=100, heat_capacity=0.15, temperature=200)
    
    temp_after_add = test_body.add_heat(20)
    print(f"After adding 20J: {temp_after_add:.2f}°C (Expected: ~201.33°C)")
    
    temp_after_sub = test_body.add_heat(-40)
    print(f"After adding -40J: {temp_after_sub:.2f}°C (Expected: ~198.67°C)")
