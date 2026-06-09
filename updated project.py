from abc import ABC, abstractmethod

# =========================
# NOTIFICATION SYSTEM
# =========================

class NotificationService:
    @staticmethod
    def notify(user, message):
        print(f"🔔 Notification to {user.name}: {message}")


# =========================
# DEVICE BASE CLASS
# =========================

class Device:
    def __init__(self, name):
        self.name = name
        self.status = "off"
        self.subscribers = []

    def subscribe(self, user):
        self.subscribers.append(user)

    def notify_users(self):
        for user in self.subscribers:
            NotificationService.notify(
                user,
                f"{self.name} status changed to {self.status}"
            )


# =========================
# DEVICES
# =========================

class Light(Device):
    def turn_on(self):
        self.status = "on"
        print(f"{self.name} is ON 💡")
        self.notify_users()

    def turn_off(self):
        self.status = "off"
        print(f"{self.name} is OFF")
        self.notify_users()


class Thermostat(Device):
    def __init__(self, name, temperature=22):
        super().__init__(name)
        self.temperature = temperature

    def set_temperature(self, temp):
        self.temperature = temp
        self.status = "active"
        print(f"{self.name} set to {self.temperature}°C")
        self.notify_users()


class DoorLock(Device):
    def lock(self):
        self.status = "locked"
        print(f"{self.name} LOCKED 🔒")
        self.notify_users()

    def unlock(self):
        self.status = "unlocked"
        print(f"{self.name} UNLOCKED 🔓")
        self.notify_users()


class CoffeeMaker(Device):
    def brew(self):
        self.status = "brewing"
        print(f"{self.name} brewing coffee ☕")
        self.notify_users()

    def turn_off(self):
        self.status = "off"
        print(f"{self.name} turned OFF")
        self.notify_users()


# =========================
# COMMAND PATTERN
# =========================

class Command(ABC):
    @abstractmethod
    def execute(self):
        pass


class LightOnCommand(Command):
    def __init__(self, light):
        self.light = light

    def execute(self):
        self.light.turn_on()


class LightOffCommand(Command):
    def __init__(self, light):
        self.light = light

    def execute(self):
        self.light.turn_off()


class SetTemperatureCommand(Command):
    def __init__(self, thermostat, temp):
        self.thermostat = thermostat
        self.temp = temp

    def execute(self):
        self.thermostat.set_temperature(self.temp)


class LockDoorCommand(Command):
    def __init__(self, door):
        self.door = door

    def execute(self):
        self.door.lock()


class UnlockDoorCommand(Command):
    def __init__(self, door):
        self.door = door

    def execute(self):
        self.door.unlock()


class BrewCoffeeCommand(Command):
    def __init__(self, coffee_maker):
        self.coffee_maker = coffee_maker

    def execute(self):
        self.coffee_maker.brew()


# =========================
# USERS (ROLE BASED)
# =========================

class User:
    def __init__(self, name):
        self.name = name
        self.role = "User"

    def execute_command(self, command):
        print("Permission denied")


class Admin(User):
    def __init__(self, name):
        super().__init__(name)
        self.role = "Admin"

    # 🔥 UPDATED: Admin can execute multiple commands at once
    def execute_command(self, command):
        if isinstance(command, (list, tuple)):
            print(f"{self.name} executed multiple commands")
            for cmd in command:
                cmd.execute()
        else:
            print(f"{self.name} executed command")
            command.execute()


class Guest(User):
    def __init__(self, name):
        super().__init__(name)
        self.role = "Guest"

    def execute_command(self, command):
        if isinstance(command, (LightOnCommand, LightOffCommand)):
            command.execute()
        else:
            print(f"{self.name} ({self.role}) not allowed")


class Child(User):
    def __init__(self, name):
        super().__init__(name)
        self.role = "Child"

    def execute_command(self, command):
        if isinstance(command, LightOnCommand):
            command.execute()
        else:
            print(f"{self.name} ({self.role}) not allowed")


# =========================
# SCHEDULER
# =========================

class ScheduledTask:
    def __init__(self, run_at, command):
        self.run_at = run_at
        self.command = command

    def execute(self):
        if isinstance(self.command, (list, tuple)):
            for cmd in self.command:
                cmd.execute()
        else:
            self.command.execute()


class Scheduler:
    def __init__(self):
        self.tasks = []

    def add_task(self, task):
        self.tasks.append(task)
        print("⏰ Task scheduled")

    def run(self, current_time):
        for task in self.tasks[:]:
            if task.run_at == current_time:
                task.execute()
                self.tasks.remove(task)


# =========================
# MAIN
# =========================


    # Devices
light = Light("Living Room Light")
thermostat = Thermostat("Nest Thermostat")
door = DoorLock("Front Door")
coffee = CoffeeMaker("Coffee Maker")

    # Users
admin = Admin("Alice")
guest = Guest("Bob")
child = Child("Charlie")

    # Subscribe for notifications
light.subscribe(admin)
light.subscribe(guest)

    # Commands
light_on = LightOnCommand(light)
light_off = LightOffCommand(light)
lock_door = LockDoorCommand(door)
set_temp = SetTemperatureCommand(thermostat, 24)
brew_coffee = BrewCoffeeCommand(coffee)

    # ✅ Admin executes multiple commands at once
admin.execute_command([
        light_off,
        brew_coffee
    ])

    # Single command behavior still works
guest.execute_command(light_off)
child.execute_command(brew_coffee)

    # ❌ Permission checks unchanged
guest.execute_command(set_temp)
admin.execute_command(set_temp)

    # Scheduling multiple commands
scheduler = Scheduler()
scheduler.add_task(
        ScheduledTask(
            "22:00",
            [light_off, lock_door]
        )
    )

print("\n--- Time Simulation ---")
scheduler.run("22:00")