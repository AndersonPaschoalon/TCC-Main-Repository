"""
Datasets binários derivados do MNIST usados pelo Ex01_ClassificationNetwork.

Cada função dataset_classification_* devolve a mesma tupla:

    x_train, y_train, x_test, y_test, labels, img_dim,
    y_train_mnist, y_test_mnist, out_size

- x_*: imagens 28x28 normalizadas em [0, 1] (float32)
- y_*: rótulo da tarefa (0/1 nas tarefas binárias, 0..9 em "numbers")
- labels: nome de cada classe, indexado pelo rótulo
- img_dim: shape de uma imagem, (28, 28)
- y_*_mnist: o dígito original, só para inspeção dos erros
- out_size: tamanho da camada de saída esperado pelos build_the_model_*
"""
import numpy as np
import tensorflow as tf


class TrainDataset:
    """Contêiner simples dos arrays de treino/teste e metadados da tarefa."""

    def __init__(self):
        self.x_train = None
        self.y_train = None
        self.x_test = None
        self.y_test = None
        self.labels = None
        self.img_dim = None
        self.y_train_mnist = None
        self.y_test_mnist = None
        self.dataset_type = "binary"


def _load_mnist():
    # Baixa para ~/.keras/datasets/mnist.npz na primeira execução.
    (x_train, y_train), (x_test, y_test) = tf.keras.datasets.mnist.load_data()
    x_train = x_train.astype(np.float32) / 255.0
    x_test = x_test.astype(np.float32) / 255.0
    return x_train, y_train, x_test, y_test


def _binary_dataset(positive_digits, labels):
    """Rótulo 1 para os dígitos em positive_digits, 0 para os demais."""
    x_train, y_train_mnist, x_test, y_test_mnist = _load_mnist()
    y_train = np.isin(y_train_mnist, positive_digits).astype(np.int32)
    y_test = np.isin(y_test_mnist, positive_digits).astype(np.int32)
    img_dim = x_train[0].shape
    out_size = 1
    return x_train, y_train, x_test, y_test, labels, img_dim, y_train_mnist, y_test_mnist, out_size


def dataset_classification_shape():
    # 0: arredondados (0, 2, 3, 5, 6, 8, 9) / 1: retos (1, 4, 7)
    return _binary_dataset([1, 4, 7], ["arredondado", "reto"])


def dataset_classification_odd_or_even():
    # 0: pares / 1: ímpares
    return _binary_dataset([1, 3, 5, 7, 9], ["par", "impar"])


def dataset_classification_larger_or_eq_5():
    # 0: 0..4 / 1: 5..9
    return _binary_dataset([5, 6, 7, 8, 9], ["menor que 5", "maior ou igual a 5"])


def dataset_classification_numbers():
    # 10 classes, rótulo = o próprio dígito.
    x_train, y_train, x_test, y_test = _load_mnist()
    labels = [str(d) for d in range(10)]
    img_dim = x_train[0].shape
    out_size = 10
    return x_train, y_train, x_test, y_test, labels, img_dim, y_train, y_test, out_size
