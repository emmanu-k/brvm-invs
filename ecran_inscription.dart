import 'package:flutter/material.dart';
import '../services/service_auth.dart';

class EcranInscription extends StatefulWidget {
  const EcranInscription({super.key});

  @override
  State<EcranInscription> createState() => _EcranInscriptionState();
}

class _EcranInscriptionState extends State<EcranInscription> {
  final _cleFormulaire = GlobalKey<FormState>();
  final _controleurEmail = TextEditingController();
  final _controleurMotDePasse = TextEditingController();
  final _controleurConfirmation = TextEditingController();
  final ServiceAuth _auth = ServiceAuth();

  bool _chargement = false;
  String? _erreur;

  Future<void> _sInscrire() async {
    if (!_cleFormulaire.currentState!.validate()) return;

    setState(() {
      _chargement = true;
      _erreur = null;
    });

    try {
      await _auth.inscription(
        email: _controleurEmail.text.trim(),
        motDePasse: _controleurMotDePasse.text,
      );
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text("Compte créé. Vous pouvez vous connecter.")),
      );
      Navigator.of(context).pop();
    } catch (e) {
      setState(() => _erreur = e.toString().replaceFirst("Exception: ", ""));
    } finally {
      if (mounted) setState(() => _chargement = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Créer un compte")),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Form(
          key: _cleFormulaire,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              TextFormField(
                controller: _controleurEmail,
                keyboardType: TextInputType.emailAddress,
                decoration: const InputDecoration(labelText: "Email", border: OutlineInputBorder()),
                validator: (valeur) => (valeur == null || !valeur.contains("@")) ? "Email invalide" : null,
              ),
              const SizedBox(height: 12),
              TextFormField(
                controller: _controleurMotDePasse,
                obscureText: true,
                decoration: const InputDecoration(labelText: "Mot de passe", border: OutlineInputBorder()),
                validator: (valeur) =>
                    (valeur == null || valeur.length < 8) ? "8 caractères minimum" : null,
              ),
              const SizedBox(height: 12),
              TextFormField(
                controller: _controleurConfirmation,
                obscureText: true,
                decoration: const InputDecoration(labelText: "Confirmer le mot de passe", border: OutlineInputBorder()),
                validator: (valeur) =>
                    (valeur != _controleurMotDePasse.text) ? "Les mots de passe ne correspondent pas" : null,
              ),
              const SizedBox(height: 8),
              if (_erreur != null)
                Padding(
                  padding: const EdgeInsets.symmetric(vertical: 8),
                  child: Text(_erreur!, style: const TextStyle(color: Colors.red)),
                ),
              const SizedBox(height: 8),
              ElevatedButton(
                onPressed: _chargement ? null : _sInscrire,
                child: _chargement
                    ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(strokeWidth: 2))
                    : const Text("S'inscrire"),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
