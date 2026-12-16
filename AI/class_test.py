class Tree:
    def __init__(self, length):
        self.length = length

    def show_length(self):
        print(self.length)

# Tree 클래스를 상속 받는다.
class PineTree(Tree):
    def show_name(self):
        print("소나무")


pine = PineTree(10.0)
pine.show_name()
pine.show_length()
