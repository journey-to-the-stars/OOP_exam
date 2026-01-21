from abc import ABC, abstractmethod


class Item:
    """Класс предмета, с которым мы будем взаимодействовать"""

    def __init__(self, item_id, name, price, quantity):
        self.name = name
        self.item_id = item_id
        self.quantity = quantity
        self.price = price
        self.location = None

    def __str__(self):
        location_info = f"на складе {self.location}" if self.location else "не на складе"
        return f"Item ID: {self.item_id}, name: {self.name}, цена: {self.price} количество: {self.quantity}, {location_info}"


class InventoryManager:
    """Менеджер инвентаря, который хранит все товары и управляет операциями"""

    def __init__(self):
        self.items = {}
        self.history = []

    def add_item(self, item, location):
        """Добавляет новый товар в систему"""
        item.location = location
        self.items[item.item_id] = item

    def get_item(self, item_id):
        """Возвращает товар по ID"""
        return self.items.get(item_id)

    def execute_operation(self, operation, item, amount):
        """Выполняет операцию и сохраняет ее в истории"""
        operation.execute(item, amount)
        self.history.append(operation)

    def undo_last_operation(self):
        """Отменяет последнюю операцию"""
        if self.history:
            operation = self.history.pop()
            operation.undo()


class Operation(ABC):
    """Абстрактный класс для дальнейших операций"""

    @abstractmethod
    def execute(self, item, amount):
        pass

    @abstractmethod
    def undo(self):
        pass


class AddItem(Operation):
    """Операция добавления товара на склад
    """

    def __init__(self, inventory_manager):
        self.inventory_manager = inventory_manager
        self.item_id = None
        self.amount = 0

    def execute(self, item, amount):
        """Добавляет указанное количество товара
        item: товар для добавления
        amount: количество для добавления"""
        if amount <= 0:
            return

        self.item_id = item.item_id
        self.amount = amount

        existing = self.inventory_manager.get_item(item.item_id)

        if existing:
            existing.quantity += amount
            return f"Добавлено {amount} товара. Количество теперь: {existing.quantity}"
        else:
            item.quantity = amount
            self.inventory_manager.add_item(item, item.location)
            return

    def undo(self):
        """Отменяет добавление"""
        if not self.item_id:
            return

        item = self.inventory_manager.get_item(self.item_id)
        if item:
            item.quantity -= self.amount
            if item.quantity <= 0:
                del self.inventory_manager.items[self.item_id]


class RemoveItem(Operation):
    """Операция удаления товара со склада"""

    def __init__(self, inventory_manager):
        self.inventory_manager = inventory_manager
        self.item_id = None
        self.amount = 0
        self.restore_data = None

    def execute(self, item, amount):
        """Удаляет указанное количество товара
        item: Объект товара для удаления
        amount: Количество для удаления"""
        if amount <= 0:
            return

        existing = self.inventory_manager.get_item(item.item_id)
        if not existing or existing.quantity < amount:
            return

        self.item_id = item.item_id
        self.amount = amount

        self.restore_data = {
            'price': existing.price,
            'location': existing.location
        }

        existing.quantity -= amount
        if existing.quantity <= 0:
            del self.inventory_manager.items[item.item_id]

    def undo(self):
        """Отменяет удаление"""

        if not self.item_id or not self.restore_data:
            return

        existing = self.inventory_manager.get_item(self.item_id)
        if existing:
            existing.quantity += self.amount
        else:
            item = Item(
                self.item_id,
                "Восстановленный товар",
                self.restore_data['price'],
                self.amount
            )
            item.location = self.restore_data['location']
            self.inventory_manager.add_item(item, item.location)


class AdjustPrice(Operation):
    """Операция изменения цены товара"""

    def __init__(self, inventory_manager):
        self.inventory_manager = inventory_manager
        self.item_id = None
        self.old_price = 0
        self.new_price = 0

    def execute(self, item, amount):
        """Изменяет цену товара на указанную величину
        item: Объект товара для добавления
        amount: Величина для изменения, может быть отрицательной, если понижаем цену"""

        existing = self.inventory_manager.get_item(item.item_id)
        if not existing:
            return

        self.item_id = item.item_id
        self.old_price = existing.price
        self.new_price = amount

        existing.price += amount
        return f"Новая цена: {existing.price}"

    def undo(self):
        """Отменяет изменение цены"""
        if not self.item_id:
            return

        item = self.inventory_manager.get_item(self.item_id)
        if item:
            item.price = self.old_price


class TransferItem(Operation):
    """Операция перемещения товара между складами"""

    def __init__(self, inventory_manager):
        self.inventory_manager = inventory_manager
        self.item_id = None
        self.old_location = None
        self.new_location = None

    def execute(self, item, new_location):
        """Перемещает товар
        item: товар для перемещения
        new_location: новый склад"""
        existing = self.inventory_manager.get_item(item.item_id)
        if not existing:
            return

        self.item_id = item.item_id
        self.old_location = existing.location
        self.new_location = new_location

        existing.location = new_location

    def undo(self):
        """Отменяет перемещение товара"""
        if not self.item_id or not self.old_location:
            return

        item = self.inventory_manager.get_item(self.item_id)
        if item:
            item.location = self.old_location


# Пример использования
if __name__ == "__main__":
    manager = InventoryManager()

    item1 = Item(1, "Лук", 15, 200)
    item2 = Item(2, "Чеснок", 20, 100)
    item3 = Item(3, "Перец", 40, 50)

    for item in [item1, item2, item3]:
        manager.add_item(item, "Основной склад")

    add_op = AddItem(manager)
    remove_op = RemoveItem(manager)
    adjust_op = AdjustPrice(manager)
    transfer_op = TransferItem(manager)

    print(manager.get_item(1))
    manager.execute_operation(add_op, item1, 20)
    print(manager.get_item(1))
    manager.undo_last_operation()
    print(manager.get_item(1))

    print('----------------')

    print(manager.get_item(1))
    manager.execute_operation(remove_op, item1, 20)
    print(manager.get_item(1))
    manager.undo_last_operation()
    print(manager.get_item(1))

    print('----------------')

    print("До перемещения:", manager.get_item(1))
    manager.execute_operation(transfer_op, item1, "Запасной склад")
    print("После перемещения:", manager.get_item(1))
    manager.undo_last_operation()
    print("После отмены:", manager.get_item(1))

    print('----------------')

    print(manager.get_item(1))
    manager.execute_operation(adjust_op, item1, 20)
    print(manager.get_item(1))
    manager.undo_last_operation()
    print(manager.get_item(1))
