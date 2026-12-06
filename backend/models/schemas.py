"""
Pydantic схемы для API
"""
from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, Field, model_validator


# === Запросы ===

class TextAnalysisRequest(BaseModel):
    """Запрос на анализ текста"""
    text: str = Field(..., min_length=10, description="Текст для анализа")


class ParseDemoRequest(BaseModel):
    """Запрос на парсинг URL"""
    url: str = Field(..., description="URL для парсинга")


# === Ответы ===

class OfferClarityAssessment(BaseModel):
    score: Optional[int] = Field(..., ge=0, le=10, description="Конкретность оффера от 0 до 10 или null")
    reason: str = Field(..., description="Обоснование балла или указание, каких сведений не хватает")


class AutomationUseCase(BaseModel):
    process: str = Field(..., description="Бизнес-процесс или задача клиента")
    input: Optional[str] = Field(..., description="Входные данные или событие")
    ai_role: Optional[str] = Field(..., description="Действия ИИ в этом процессе")
    integrations: List[str] = Field(..., description="Подключаемые системы, явно названные в материале")
    output: Optional[str] = Field(..., description="Результат для клиента")


class AutomationPrice(BaseModel):
    type: Literal["from", "fixed", "range", "average", "hourly"] = Field(
        ..., description="Цена от суммы, фиксированная цена, диапазон, средний чек или почасовая ставка"
    )
    amount: float = Field(..., ge=0, allow_inf_nan=False, description="Сумма или нижняя граница диапазона")
    amount_to: Optional[float] = Field(..., ge=0, allow_inf_nan=False, description="Верхняя граница диапазона или null")
    currency: Optional[str] = Field(..., description="Валюта, например RUB")
    billing_period: Optional[Literal["one_time", "hour", "month", "year"]] = Field(
        ..., description="Разовый платёж или период оплаты"
    )

    @model_validator(mode="after")
    def validate_price(self) -> "AutomationPrice":
        if self.type == "range":
            if self.amount_to is None or self.amount_to < self.amount:
                raise ValueError("Диапазон цены должен содержать обе границы в правильном порядке.")
        elif self.amount_to is not None:
            raise ValueError("Верхняя граница указывается только для диапазона цены.")

        if self.type == "fixed" and self.billing_period == "hour":
            self.type = "hourly"
        if self.type == "hourly":
            self.billing_period = "hour"
        return self


class AutomationCommercialTerm(BaseModel):
    service: str = Field(..., description="Услуга, этап или тариф, к которым относятся условия")
    price: Optional[AutomationPrice] = Field(..., description="Опубликованная цена или null")
    timeline: Optional[str] = Field(..., description="Срок с указанием этапа, если он назван")
    pilot: Optional[str] = Field(..., description="Условия пилота, аудита или прототипа")
    support: Optional[str] = Field(..., description="Условия сопровождения")
    source: Optional[str] = Field(..., description="Заголовок, таблица или фрагмент с этими условиями")


class AutomationCaseEvidence(BaseModel):
    claim: str = Field(..., description="Заявление и его цифры в контексте конкретного кейса или расчёта")
    type: Literal["case_description", "demo", "estimate", "reported_measurement"] = Field(
        ..., description="Описание кейса, демонстрация, расчёт или заявленное поставщиком измерение"
    )
    source: str = Field(..., description="Место в предоставленном материале, подтверждающее извлечение")
    measurement_method: Optional[str] = Field(..., description="Описанный способ измерения или null")


class AIAutomationAnalysis(BaseModel):
    """Профиль предложения конкурента по AI-автоматизации."""

    offer_clarity_score: OfferClarityAssessment
    use_cases: List[AutomationUseCase]
    commercial_terms: List[AutomationCommercialTerm]
    case_evidence: List[AutomationCaseEvidence] = Field(
        ..., description="Описания конкретных внедрений, демонстрации, расчёты или заявленные измерения"
    )
    questions_to_verify: List[str]


def _empty_ai_automation() -> AIAutomationAnalysis:
    return AIAutomationAnalysis(
        offer_clarity_score=OfferClarityAssessment(
            score=None, reason="Недостаточно сведений о предложении по AI-автоматизации."
        ),
        use_cases=[],
        commercial_terms=[],
        case_evidence=[],
        questions_to_verify=[],
    )


class CompetitorAnalysis(BaseModel):
    """Структурированный анализ конкурента"""
    strengths: List[str] = Field(default_factory=list, description="Сильные стороны")
    weaknesses: List[str] = Field(default_factory=list, description="Слабые стороны")
    unique_offers: List[str] = Field(default_factory=list, description="Уникальные предложения")
    recommendations: List[str] = Field(default_factory=list, description="Рекомендации")
    summary: str = Field("", description="Общее резюме")
    ai_automation: AIAutomationAnalysis = Field(default_factory=_empty_ai_automation)


class ImageAnalysis(BaseModel):
    """Анализ изображения"""
    description: str = Field("", description="Описание изображения")
    marketing_insights: List[str] = Field(default_factory=list, description="Маркетинговые инсайты")
    visual_style_score: int = Field(0, ge=0, le=10, description="Оценка визуального стиля (0-10)")
    visual_style_analysis: str = Field("", description="Анализ визуального стиля")
    recommendations: List[str] = Field(default_factory=list, description="Рекомендации")
    ai_automation: AIAutomationAnalysis = Field(default_factory=_empty_ai_automation)


class ParsedContent(BaseModel):
    """Результат парсинга страницы"""
    url: str
    title: Optional[str] = None
    h1: Optional[str] = None
    first_paragraph: Optional[str] = None
    analysis: Optional[CompetitorAnalysis] = None
    error: Optional[str] = None


class TextAnalysisResponse(BaseModel):
    """Ответ на анализ текста"""
    success: bool
    analysis: Optional[CompetitorAnalysis] = None
    error: Optional[str] = None


class ImageAnalysisResponse(BaseModel):
    """Ответ на анализ изображения"""
    success: bool
    analysis: Optional[ImageAnalysis] = None
    error: Optional[str] = None


class ParseDemoResponse(BaseModel):
    """Ответ на парсинг"""
    success: bool
    data: Optional[ParsedContent] = None
    error: Optional[str] = None


# === История ===

class HistoryItem(BaseModel):
    """Элемент истории"""
    id: str
    timestamp: datetime
    request_type: str  # "text", "image", "parse"
    request_summary: str
    response_summary: str
    url: Optional[str] = None
    ai_automation: Optional[AIAutomationAnalysis] = None


class HistoryResponse(BaseModel):
    """Ответ со списком истории"""
    items: List[HistoryItem]
    total: int

