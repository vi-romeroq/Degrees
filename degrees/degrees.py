import csv
import sys

from util import Node, StackFrontier, QueueFrontier

# Maps names to a set of corresponding person_ids
names = {}

# Maps person_ids to a dictionary of: name, birth, movies (a set of movie_ids)
people = {}

# Maps movie_ids to a dictionary of: title, year, stars (a set of person_ids)
movies = {}


def load_data(directory):
    """
    Load data from CSV files into memory.
    """
    # Load people
    with open(f"{directory}/people.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            people[row["id"]] = {
                "name": row["name"],
                "birth": row["birth"],
                "movies": set()
            }
            if row["name"].lower() not in names:
                names[row["name"].lower()] = {row["id"]}
            else:
                names[row["name"].lower()].add(row["id"])

    # Load movies
    with open(f"{directory}/movies.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            movies[row["id"]] = {
                "title": row["title"],
                "year": row["year"],
                "stars": set()
            }

    # Load stars
    with open(f"{directory}/stars.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                people[row["person_id"]]["movies"].add(row["movie_id"])
                movies[row["movie_id"]]["stars"].add(row["person_id"])
            except KeyError:
                pass


def main():
    if len(sys.argv) > 2:
        sys.exit("Usage: python degrees.py [directory]")
    directory = sys.argv[1] if len(sys.argv) == 2 else "large"

    # Load data from files into memory
    print("Loading data...")
    load_data(directory)
    print("Data loaded.")

    source = person_id_for_name(input("Name: "))
    if source is None:
        sys.exit("Person not found.")
    target = person_id_for_name(input("Name: "))
    if target is None:
        sys.exit("Person not found.")

    path = shortest_path(source, target)

    if path is None:
        print("Not connected.")
    else:
        degrees = len(path)
        print(f"{degrees} degrees of separation.")
        path = [(None, source)] + path
        for i in range(degrees):
            person1 = people[path[i][1]]["name"]
            person2 = people[path[i + 1][1]]["name"]
            movie = movies[path[i + 1][0]]["title"]
            print(f"{i + 1}: {person1} and {person2} starred in {movie}")


def shortest_path(source, target):
    """
    Returns the shortest list of (movie_id, person_id) pairs
    that connect the source to the target.

    If no possible path, returns None.
    """

    # 1. Crear el nodo inicial.
    # State: ID del actor actual (source).
    # Parent: None (no tiene padre porque es el inicio).
    # Action: None (no llegamos aquí por ninguna película).
    start = Node(state=source, parent=None, action=None)

    # 2. Inicializar la Frontera (QueueFrontier para usar BFS).
    # BFS garantiza el camino más corto al explorar por capas.
    frontier = QueueFrontier()
    frontier.add(start)

    # 3. Inicializar el Set de Explorados.
    # Aquí anotamos qué actores ya procesamos para evitar ciclos infinitos.
    explored = set()

    # 4. Bucle principal: Mientras queden nodos por explorar en la frontera...
    while not frontier.empty():

        # Sacamos el siguiente nodo de la cola (FIFO).
        node = frontier.remove()

        # Si ya llegamos al final de la cola y no encontramos, seguimos.
        # Agregamos al actor actual a "explorado".
        explored.add(node.state)

        # 5. Expandir vecinos (personas que actuaron con el actor actual).
        for movie_id, person_id in neighbors_for_person(node.state):

            # Solo procesamos si NO está en frontera Y NO está explorado.
            if not frontier.contains_state(person_id) and person_id not in explored:

                # Creamos el nodo hijo.
                # Conectamos este nodo con su padre (node) y la película (action).
                child = Node(state=person_id, parent=node, action=movie_id)

                # 6. Test de Objetivo (Early Goal Test).
                # Verificamos si este vecino es a quien buscamos ANTES de añadirlo a la cola.
                if child.state == target:
                    # ¡Lo encontramos! Reconstruimos el camino hacia atrás.
                    path = []
                    while child.parent is not None:
                        path.append((child.action, child.state))
                        child = child.parent
                    path.reverse() # Invertimos para ir de Source -> Target
                    return path

                # Si no es el objetivo, lo añadimos a la cola para explorar sus vecinos después.
                frontier.add(child)

    # Si la frontera se vacía y no encontramos nada, no hay conexión.
    return None


def person_id_for_name(name):
    """
    Returns the IMDB id for a person's name,
    resolving ambiguities as needed.
    """
    person_ids = list(names.get(name.lower(), set()))
    if len(person_ids) == 0:
        return None
    elif len(person_ids) > 1:
        print(f"Which '{name}'?")
        for person_id in person_ids:
            person = people[person_id]
            name = person["name"]
            birth = person["birth"]
            print(f"ID: {person_id}, Name: {name}, Birth: {birth}")
        try:
            person_id = input("Intended Person ID: ")
            if person_id in person_ids:
                return person_id
        except ValueError:
            pass
        return None
    else:
        return person_ids[0]


def neighbors_for_person(person_id):
    """
    Returns (movie_id, person_id) pairs for people
    who starred with a given person.
    """
    movie_ids = people[person_id]["movies"]
    neighbors = set()
    for movie_id in movie_ids:
        for person_id in movies[movie_id]["stars"]:
            neighbors.add((movie_id, person_id))
    return neighbors


if __name__ == "__main__":
    main()
