EXPENSE_CATEGORIES = [
    "Nourriture",
    "Transport",
    "Logement",
    "Loisirs",
    "Santé",
    "Shopping",
    "Abonnements",
    "Autre",
]

SHEET_COLUMNS = ["Date", "Montant", "Devise", "Catégorie", "Description", "Message original"]

# Messages en français
MESSAGES = {
    "welcome": (
        "Bienvenue sur Budget Bot ! 🎉\n\n"
        "Envoyez-moi vos dépenses par texte ou message vocal.\n"
        "Exemple : « J'ai payé 15 euros pour une pizza ce midi »\n\n"
        "Commandes :\n"
        "• /aide - Afficher l'aide\n"
        "• /bilan - Résumé du mois\n"
        "• /lien - Lien vers votre Google Sheet\n\n"
        "Vous avez 7 jours d'essai gratuit. Profitez-en !"
    ),
    "help": (
        "📋 *Comment utiliser Budget Bot :*\n\n"
        "Envoyez vos dépenses en texte ou vocal :\n"
        "• « Pizza 12 euros »\n"
        "• « Métro 1.90€ »\n"
        "• « J'ai payé 50€ de courses »\n"
        "• « Loyer 850 euros »\n\n"
        "Commandes :\n"
        "• /aide - Cette aide\n"
        "• /bilan - Résumé du mois en cours\n"
        "• /lien - Lien vers votre Google Sheet"
    ),
    "subscription_expired": (
        "Votre essai gratuit est terminé.\n"
        "Pour continuer à utiliser Budget Bot, abonnez-vous pour seulement 2€/mois.\n"
        "Cliquez ici pour vous abonner : {checkout_url}"
    ),
    "expense_confirmed": (
        "✅ Dépense enregistrée :\n"
        "  {description} : {amount} {currency}\n"
        "  Catégorie : {category}\n"
        "  Date : {date}"
    ),
    "expense_not_understood": (
        "Je n'ai pas compris de dépense dans ce message.\n"
        "Essayez par exemple : « pizza 12 euros » ou « métro 1.90€ »"
    ),
    "transcription_result": "🎤 J'ai compris : « {text} »",
    "sheet_created": "📊 Votre tableau a été créé !\nVoici le lien : {link}",
    "monthly_summary_header": "📊 *Bilan du mois ({month}) :*\n\nTotal : {total} €\n\nPar catégorie :",
    "monthly_summary_line": "  • {category} : {amount} €",
    "monthly_summary_empty": "Aucune dépense enregistrée ce mois-ci.",
    "error": "Désolé, une erreur est survenue. Veuillez réessayer.",
}
