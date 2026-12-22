from http import HTTPStatus

from fastapi import APIRouter

from app.config.dependencies import LoanServiceDep, UserServiceDep
from app.dto import CreateLoanDTO, LoanDTO, UpdateLoanDTO

router = APIRouter(prefix="/api/loans", tags=["Выдачи"])


@router.get("", summary="Получить все выдачи")
def get_all_loans(service: LoanServiceDep) -> list[LoanDTO]:
    return [LoanDTO.from_entity(loan) for loan in service.find_all()]


@router.get("/active", summary="Получить невозвращённые выдачи")
def get_active_loans(service: LoanServiceDep) -> list[LoanDTO]:
    return [LoanDTO.from_entity(loan) for loan in service.find_active_loans()]


@router.get("/overdue", summary="Получить просроченные выдачи")
def get_overdue_loans(service: LoanServiceDep) -> list[LoanDTO]:
    return [LoanDTO.from_entity(loan) for loan in service.find_overdue_loans()]


@router.get("/user/{user_id}", summary="Получить выдачи пользователя")
def get_user_loans(
    user_id: int, service: LoanServiceDep, user_service: UserServiceDep
) -> list[LoanDTO]:
    user = user_service.get_by_id(user_id)
    return [LoanDTO.from_entity(loan) for loan in service.find_by_user_id(user.id)]


@router.get("/{loan_id}", summary="Получить выдачу по ID")
def get_loan_by_id(loan_id: int, service: LoanServiceDep) -> LoanDTO:
    return LoanDTO.from_entity(service.get_by_id(loan_id))


@router.post("", status_code=HTTPStatus.CREATED, summary="Выдать книгу")
def create_loan(dto: CreateLoanDTO, service: LoanServiceDep) -> LoanDTO:
    return LoanDTO.from_entity(service.create(dto))


@router.put("/{loan_id}", summary="Продлить выдачу")
def extend_loan(loan_id: int, dto: UpdateLoanDTO, service: LoanServiceDep) -> LoanDTO:
    return LoanDTO.from_entity(service.extend(loan_id, dto))


@router.post("/{loan_id}/return", summary="Вернуть книгу")
def return_book(loan_id: int, service: LoanServiceDep) -> LoanDTO:
    return LoanDTO.from_entity(service.return_book(loan_id))


@router.delete(
    "/{loan_id}", status_code=HTTPStatus.NO_CONTENT, summary="Удалить выдачу"
)
def delete_loan(loan_id: int, service: LoanServiceDep) -> None:
    service.delete_by_id(loan_id)
