from aiogram import F, Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from src.keyboards import inline_buttons

router = Router()
users_data = {}


class Register(StatesGroup):
    name = State()
    age = State()
    confirm = State()


@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(f"Привет, {message.from_user.first_name}!")


@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "/start - приветствие\n"
        "/help - список команд\n"
        "/register - регистрация\n"
        "/profile - профиль"
    )


@router.message(Command("register"))
async def cmd_register(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(Register.name)
    await message.answer("Шаг 1: Введите ваше имя:")


@router.message(Command("profile"))
async def cmd_profile(message: Message):
    user_id = message.from_user.id

    if user_id in users_data:
        data = users_data[user_id]
        await message.answer(
            f"Ваши данные:\nИмя — {data['name']}\nВозраст — {data['age']}"
        )
    else:
        await message.answer("Вы не зарегистрированы. Напишите /register, чтобы пройти регистрацию.")


@router.message(Register.name, F.text)
async def get_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(Register.age)
    await message.answer("Шаг 2: Введите ваш возраст:")


@router.message(Register.age)
async def get_age(message: Message, state: FSMContext):
    try:
        age = int(message.text)
    except (ValueError, TypeError):
        await message.answer("Это не число! Пожалуйста, введите возраст цифрами:")
        return

    if age <= 0:
        await message.answer("Возраст должен быть больше нуля:")
        return

    await state.update_data(age=age)
    data = await state.get_data()
    await state.set_state(Register.confirm)

    await message.answer(
        f"Имя — {data['name']}\nВозраст — {data['age']}",
        reply_markup=inline_buttons
    )


@router.callback_query(Register.confirm, F.data == "confirm_reg")
async def confirm_reg(callback: CallbackQuery, state: FSMContext):
    users_data[callback.from_user.id] = await state.get_data()
    await callback.message.answer("Регистрация завершена!")
    await state.clear()
    await callback.answer()


@router.callback_query(Register.confirm, F.data == "restart_reg")
async def restart_reg(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await state.set_state(Register.name)
    await callback.message.answer("Начнем заново. Шаг 1: Введите ваше имя:")
    await callback.answer()