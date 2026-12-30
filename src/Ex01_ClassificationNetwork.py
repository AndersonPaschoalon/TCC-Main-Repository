"""
== EXERCÍCIO ==

Classificar imagens do dataset MNIST utilizando regressão linear, nas seguintes categorias:

1) Classificar entre 10 digitos

2) Numeros Pares vs Impares:
    - 0, 2, 4, 6, 8,
    - 1, 3, 5, 7, 9
3) Numeros arredondados vs retos:
    - 0, 2, 3, 5, 6, 8, 9
    - 1, 4, 7
4) Numeros maiories ou iguais a 5
    - 0, 1, 2, 3, 4
    - 5, 6, 7, 8, 9


Utilizar os seguintes modelos:

1) Regressão Linear
2) Rede Neural NPL
3) Vgg19

Para cada caso, plotar:

1) Acurácia
2) Erro
3) Matriz de confusão
4) Exemplos de sucesso e erro.

=======================

"""
import argparse
import os

import matplotlib

# Backend sem display: o script roda em nó de compute (sem X11) e só
# salva figuras em arquivo.
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import tensorflow as tf
from sklearn.metrics import confusion_matrix
from tensorflow.keras.applications.vgg16 import VGG16
from tensorflow.keras.layers import Input, Conv2D, Dense, Flatten, Dropout
from tensorflow.keras.models import Model
from tensorflow.keras.utils import to_categorical

from Utils import Utils
from TrainDataset import (
    TrainDataset,
    dataset_classification_larger_or_eq_5,
    dataset_classification_numbers,
    dataset_classification_odd_or_even,
    dataset_classification_shape,
)

# Constants
EX_01_FOLDER = "Ex_01/"
MODELS = ["mlp", "linear-regression", "cnn", "vgg"]
DATASETS = ["shape", "odd-or-even", "larger-or-eq-5"]


########################################################################################################################
# Build the models
########################################################################################################################


def build_the_model_linear_regression(input_shape, out_size=1):
    model = tf.keras.models.Sequential([
        tf.keras.layers.Input(shape=input_shape),
        tf.keras.layers.Flatten(),
        tf.keras.layers.Dense(1, activation='sigmoid')
    ])
    # model optimizer
    model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
    return model


def build_the_model_mlp(input_shape, out_size=1):
    # [in] -> [100] -> 200 -> [out]
    dl1 = 100
    dl2 = 200
    func_dense = 'relu'
    func_out = 'sigmoid'
    model_optimizer = 'adam'
    cost_function = 'binary_crossentropy'
    set_of_metrics = ['accuracy']
    dropout_percentage = 0.2
    i = Input(shape=input_shape)
    x = Flatten()(i)
    x = Dense(dl1, activation=func_dense)(x)
    x = Dropout(dropout_percentage)(x)
    x = Dense(dl2, activation=func_dense)(x)
    x = Dense(out_size, activation=func_out)(x)
    model = Model(i, x)
    # Compile the model
    model.compile(optimizer=model_optimizer,
                  loss=cost_function,
                  metrics=set_of_metrics)
    return model


def thresholded_sigmoid(x, threshold=0.5):
    """
    Custom activation function that applies a threshold to the output values.
    """
    return tf.cast(tf.greater(tf.sigmoid(x), threshold), dtype='float32')


def build_the_model_cnn(input_shape, out_size):
    # model hyperparameters
    kernel_size = (3, 3)
    cl1 = 32
    cl2 = 64
    cl3 = 128
    dl1 = 1024
    dl2 = out_size * 2
    strides = 2
    actv_function_conv = 'relu'
    actv_function_dense = 'relu'
    loss_function = 'sparse_categorical_crossentropy'
    actv_function_out = 'sigmoid'
    optimizer_func = 'adam'
    # model build
    input_shape = (input_shape[0], input_shape[1], 1)
    i = Input(shape=input_shape)
    x = Conv2D(cl1, kernel_size=kernel_size, strides=strides, activation=actv_function_conv)(i)
    x = Conv2D(cl2, kernel_size=kernel_size, strides=strides, activation=actv_function_conv)(x)
    x = Conv2D(cl3, kernel_size=kernel_size, strides=strides, activation=actv_function_conv)(x)
    x = Flatten()(x)
    x = Dropout(0.5)(x)
    x = Dense(dl1, activation=actv_function_dense)(x)
    x = Dropout(0.2)(x)
    # actv_function_out = thresholded_sigmoid
    x = Dense(dl2, activation=actv_function_out)(x)
    model = Model(i, x)
    # compile
    model.compile(optimizer=optimizer_func,
                  loss=loss_function,
                  metrics=['accuracy'])
    return model


def vgg_preprocess_images_mnist2(images, labels):
    img_3c = np.repeat(images[..., np.newaxis], 3, axis=-1)
    # loop over each image and apply the padding
    padded_arr = np.pad(img_3c, [(0, 0), (10, 10), (10, 10), (0, 0)], mode='constant')
    print("mnist_image_vec.shape:", padded_arr.shape)
    labels_one_hot = binary_to_one_hot(labels)
    dim = padded_arr[0].shape
    return padded_arr, labels_one_hot, dim


def binary_to_one_hot(vec_vals):
    categorical_labels = to_categorical(vec_vals, num_classes=2)
    return categorical_labels


def build_the_model_vgg(input_shape, out_size=1):
    # add a preprocessing layer to the front of VGG
    vgg = VGG16(input_shape=(32, 32, 3),
                weights='imagenet',  # wich pre-trained wheits we want
                include_top=False)  # we want everything, except the laast layer

    # dont train existing weights
    for layer in vgg.layers:
        layer.trainable = False

    # out layers = you can add more if you want
    x = Flatten()(vgg.output)
    x = Dense(1000, activation='relu')(x)
    prediction = Dense(out_size, activation='softmax')(x)

    # create the model object
    model = Model(inputs=vgg.input, outputs=prediction)

    # view the structure of the model
    model.summary()

    # tell the model waht cost and optimization method to use
    model.compile(
        loss='categorical_crossentropy',
        optimizer='rmsprop',
        metrics=['accuracy']
    )

    return model


def build_the_model_vgg2(input_shape, out_size):
    # add a preprocessing layer to the front of VGG
    vgg = VGG16(input_shape=input_shape,
                weights='imagenet',
                include_top=False)

    # don't train existing weights
    for layer in vgg.layers:
        layer.trainable = False

    # add custom layers
    x = Flatten()(vgg.output)
    x = Dense(128, activation='relu')(x)
    x = Dropout(0.5)(x)
    x = Dense(out_size, activation='sigmoid')(x)

    # create the model object
    model = Model(inputs=vgg.input, outputs=x)

    # view the structure of the model
    model.summary()

    # compile the model
    model.compile(loss='binary_crossentropy',
                  optimizer='adam',
                  metrics=['accuracy'])

    return model


def fit_the_model_linear_regression(input_shape, x_train, y_train, x_test, y_test, n_epochs):
    model = build_the_model_linear_regression(input_shape)
    # Train the model
    r = model.fit(x_train, y_train, validation_data=(x_test, y_test), epochs=n_epochs)

    # evaluate the model
    print("Train score: ", model.evaluate(x_train, y_train))
    print("Test score: ", model.evaluate(x_test, y_test))

    # plot what's returned
    plt.clf()
    plt.plot(r.history['loss'], label='loss')
    plt.plot(r.history['val_loss'], label='val_loss')
    plt.legend()
    plt.savefig(EX_01_FOLDER + "LR_ClassificationNetwork_Error")

    plt.clf()
    plt.plot(r.history['accuracy'], label='acc')
    plt.plot(r.history['val_accuracy'], label='val_acc')
    plt.legend()
    plt.savefig(EX_01_FOLDER + "LR_ClassificationNetwork_Accuracy")


def fit_the_model_and_test(model,
                           model_name,
                           classification_dataset,
                           train_dataset: TrainDataset,
                           n_epochs,
                           out_dir,
                           out_type):
    # model = build_the_model_mlp(train_dataset.input_shape)
    # Train the model
    file_prefix = model_name + "_" + classification_dataset
    x_train = np.array(train_dataset.x_train)
    x_test = np.array(train_dataset.x_test)
    print("Fitting de model...")
    print("* x_train.shape:", x_train.shape)
    print("* x_test.shape:", x_test.shape)
    print("* y_train.shape:", train_dataset.y_train.shape)
    print("* y_test.shape:", train_dataset.y_test.shape)
    print("* y_train[:10]:", train_dataset.y_train[:10])
    print("* y_test[:10]:", train_dataset.y_test[:10])

    r = model.fit(x_train,
                  train_dataset.y_train,
                  validation_data=(x_test, train_dataset.y_test),
                  epochs=n_epochs)

    train_score = model.evaluate(train_dataset.x_train, train_dataset.y_train)
    test_score = model.evaluate(train_dataset.x_test, train_dataset.y_test)
    print("Train score: ", train_score)
    print("Test score: ", test_score)
    score_file = out_dir + file_prefix + "_modelScore.txt"
    with open(score_file, "w") as f:
        text = "Model Score for Model:" + model_name + ", Dataset:" + classification_dataset + ", n_epochs:" + \
               str(n_epochs) + "\n\n"
        text += "Train score -  Loss:" + str(train_score[0]) + ", Accuracy: " + str(train_score[1]) + "\n"
        text += "Test score -  Loss:" + str(test_score[0]) + ", Accuracy: " + str(test_score[1]) + "\n\n"
        f.write(text)

    # plot what's returned
    plt.clf()
    plt.plot(r.history['loss'], label='loss')
    plt.plot(r.history['val_loss'], label='val_loss')
    plt.legend()
    plt.savefig(out_dir + file_prefix + "_ClassificationNetwork_Error")

    plt.clf()
    plt.plot(r.history['accuracy'], label='acc')
    plt.plot(r.history['val_accuracy'], label='val_acc')
    plt.legend()
    plt.savefig(out_dir + file_prefix + "_ClassificationNetwork_Accuracy")

    # make predictions
    print("Making some predictions...")
    # (y_train_mnist, y_test_mnist) = train_dataset.y_mnist()
    (y_train_mnist, y_test_mnist) = train_dataset.y_train_mnist, train_dataset.y_test_mnist
    p_test = []
    y_test_index = []
    if out_type == "one-hot":
        print(">> One-hot classes")
        p_test = model.predict(train_dataset.x_test).argmax(axis=1)
        p_test = np.round(p_test).flatten()
        y_test_index = list(np.array(train_dataset.y_test).argmax(axis=1))
        # y_test_index = train_dataset.y_test
    elif out_type == "one-hot-out-and-test":  # binary
        print(">> Binary classes")
        p_test = model.predict(train_dataset.x_test).argmax(axis=1)
        p_test = np.round(p_test).flatten()
        y_test_index = train_dataset.y_test
    else:  # binary
        print(">> Binary classes")
        p_test = model.predict(train_dataset.x_test)
        p_test = np.round(p_test).flatten().astype(int)
        y_test_index = train_dataset.y_test
    # print 15 predictions
    for i in range(15):
        if train_dataset.dataset_type == "binary":
            # print("Prediction: ", p_test[i], ", Actual:", train_dataset.y_test[i].flatten()[0], ", Mnist Value:", y_test_mnist[i])
            print("Prediction: ", p_test[i], ", Actual:", y_test_index[i], ", Mnist Value:", y_test_mnist[i])
        elif train_dataset.dataset_type == "one-hot":
            print("Prediction: ", p_test[i], ", Actual:", y_test_index[i], ", Mnist Value:", y_test_mnist[i])
    # show some misclassified examples
    the_labels = train_dataset.labels
    misclassified_idx = []
    iter_range = min(len(p_test), len(y_test_index))
    print("iter_range:", iter_range)
    for i in range(iter_range):
        if p_test[i] != y_test_index[i]:
            misclassified_idx.append(i)
    print("misclassified_idx:", misclassified_idx)

    # confusion matrix
    cm = confusion_matrix(y_test_index, p_test)
    print("train_dataset.labels:", train_dataset.labels)
    Utils.plot_confusion_matrix(cm,
                                train_dataset.labels,
                                out_file_name=out_dir + file_prefix + "_confusion_matrix")
    print("Confusion Matrix:", cm)

    count = 0
    n_miss_examples = min(3, len(misclassified_idx))
    i = 0
    while count < n_miss_examples:
        i = np.random.choice(misclassified_idx)
        print("Misclassified sample: ", i)
        print("int(train_dataset.y_test[i]):", int(y_test_index[i]))
        print("the_labels[int(train_dataset.y_test[i])]:", the_labels[int(y_test_index[i])])
        print("int(p_test[i]):", int(p_test[i]))
        print("the_labels[int(p_test[i])]:", the_labels[int(p_test[i])])

        the_title = "TrueLabel: " + the_labels[int(y_test_index[i])] + ", Predicted:" + the_labels[
            int(p_test[i])] + ", Mnist:" + str(y_test_mnist[i])
        print("The Title:", the_title)
        plt.clf()
        plt.imshow(train_dataset.x_test[i])
        plt.title(the_title)
        plt.savefig(out_dir + file_prefix + "_misclassified_" + str(count))
        count += 1


# model_name: mlp, linear_regression, cnn, vgg19
# classification_dataset: shape, odd_or_even, larger_or_eq_5
# out-type: binary or one-hot
def run_test(model_name, classification_dataset, n_epochs, debug=False, out_dir=EX_01_FOLDER):
    out_type = "binary"
    os.makedirs(out_dir, exist_ok=True)
    td = TrainDataset()
    if classification_dataset == "shape":
        x_train, y_train, x_test, y_test, labels, img_dim, y_train_mnist, y_test_mnist, out_size = \
            dataset_classification_shape()
    elif classification_dataset == "odd-or-even":
        x_train, y_train, x_test, y_test, labels, img_dim, y_train_mnist, y_test_mnist, out_size = \
            dataset_classification_odd_or_even()
    elif classification_dataset == "larger-or-eq-5":
        x_train, y_train, x_test, y_test, labels, img_dim, y_train_mnist, y_test_mnist, out_size = \
            dataset_classification_larger_or_eq_5()
    else:  # classification_dataset == "numbers":
        # TODO - not implemented
        print("todo: not implemented")
        td.dataset_type = "one-hot"
        x_train, y_train, x_test, y_test, labels, img_dim, y_train_mnist, y_test_mnist, out_size = \
            dataset_classification_numbers()

    if debug:
        subset = 100
        td.x_train = x_train[:subset]
        td.y_train = y_train[:subset]
        td.x_test = x_test[:subset]
        td.y_test = y_test[:subset]
        td.labels = labels
        td.img_dim = img_dim
        td.y_train_mnist = y_train_mnist[:subset]
        td.y_test_mnist = y_test_mnist[:subset]
    else:
        td.x_train = x_train
        td.y_train = y_train
        td.x_test = x_test
        td.y_test = y_test
        td.labels = labels
        td.img_dim = img_dim
        td.y_train_mnist = y_train_mnist
        td.y_test_mnist = y_test_mnist
    model = None
    if model_name == "mlp":
        model = build_the_model_mlp(td.img_dim, out_size=out_size)
    elif model_name == "linear-regression":
        model = build_the_model_linear_regression(td.img_dim, out_size=out_size)
    elif model_name == "vgg":
        td.x_train, td.y_train, td.img_dim = vgg_preprocess_images_mnist2(td.x_train, td.y_train)
        td.x_test, td.y_test, _ = vgg_preprocess_images_mnist2(td.x_test, td.y_test)
        td.dataset_type = "one-hot"
        out_size = len(td.y_train[0])
        out_type = "one-hot"
        print("out_size:", out_size)
        # model = build_the_model_vgg(td.img_dim, out_size=out_size)
        model = build_the_model_vgg2(td.img_dim, out_size=out_size)
        # reshape input images to be in the right format
    elif model_name == "cnn":
        td.dataset_type = "one-hot"
        out_type = "one-hot-out-and-test"
        # Conv2D espera um canal explícito: (N, 28, 28) -> (N, 28, 28, 1).
        td.x_train = np.asarray(td.x_train)[..., np.newaxis]
        td.x_test = np.asarray(td.x_test)[..., np.newaxis]
        model = build_the_model_cnn(td.img_dim, out_size=out_size)
    else:
        raise ValueError(f"modelo desconhecido: {model_name}")
    model.summary()
    fit_the_model_and_test(model=model,
                           model_name=model_name,
                           classification_dataset=classification_dataset,
                           train_dataset=td,
                           n_epochs=n_epochs,
                           out_dir=out_dir,
                           out_type=out_type)


def test():
    print("run tests here")
    # _test_image_data_generator()


def print_header(msg):
    print("***********************************************************************************************************")
    print("** ", msg)
    print("***********************************************************************************************************")
    print("")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Classificação binária sobre o MNIST (LR, MLP, CNN, VGG16).")
    parser.add_argument("--model", nargs="+", choices=MODELS, default=MODELS,
                        help="modelo(s) a treinar (default: todos)")
    parser.add_argument("--dataset", nargs="+", choices=DATASETS, default=DATASETS,
                        help="tarefa(s) de classificação (default: todas)")
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--debug", action="store_true",
                        help="usa só 100 amostras de treino/teste (smoke test rápido)")
    parser.add_argument("--out-dir", default=EX_01_FOLDER,
                        help="pasta de saída das figuras e scores (default: %(default)s)")
    return parser.parse_args()


def main():
    args = parse_args()
    out_dir = os.path.join(args.out_dir, "")
    print("GPUs visíveis:", tf.config.list_physical_devices("GPU"))
    for model_name in args.model:
        print_header(model_name.upper())
        for dataset in args.dataset:
            run_test(model_name=model_name, classification_dataset=dataset,
                     n_epochs=args.epochs, debug=args.debug, out_dir=out_dir)


if __name__ == '__main__':
    main()
    # test()
