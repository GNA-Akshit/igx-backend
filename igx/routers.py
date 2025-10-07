class DatabaseRouter:
    """
    A router to control all database operations on models in the
    gas application.
    """
    
    # Models that should be routed to the user_db
    user_models = {
        'gas.IgxUser',
        'gas.IgxSessionToken', 
        'gas.IgxAccessType',
        'gas.IgxUnauthorizedRequestAttempt',
        'gas.IgxApiRequest',
        'gas.IgxOtp',
        'gas.ApiRequest',
        'gas.AccessType',
        'gas.UnauthorizedRequestAttempt',
        'gas.PasswordResetOTP',
        'gas.PasswordResetToken',
    }
    
    # Models that should stay in the default database
    default_models = {
        'gas.Consumption',
        'gas.LngImport',
        'gas.ProductionType',
        'gas.SectorType',
        'gas.State',
        'gas.Sector',
        'gas.PowerStation',
        'gas.PowerStationSector',
        'gas.Production',
        'gas.LngTerminal',
        'gas.GasPipeline',
        'gas.MarketTrade',
        'gas.CbgPlantRecord',
        'gas.CgdProgress',
        'gas.LngUtilization',
        'gas.CbgPlant',
        'gas.PiDash',
    }

    def db_for_read(self, model, **hints):
        """Suggest the database to read from."""
        if model._meta.label in self.user_models:
            return 'user_db'
        elif model._meta.label in self.default_models:
            return 'default'
        return None

    def db_for_write(self, model, **hints):
        """Suggest the database to write to."""
        if model._meta.label in self.user_models:
            return 'user_db'
        elif model._meta.label in self.default_models:
            return 'default'
        return None

    def allow_relation(self, obj1, obj2, **hints):
        """Determine if a relationship between two objects should be allowed."""
        db_set = {'default', 'user_db'}
        if obj1._state.db in db_set and obj2._state.db in db_set:
            return True
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """Ensure that certain apps' models get created on the right database."""
        if app_label == 'gas':
            if model_name:
                model_label = f'{app_label}.{model_name}'
                if model_label in self.user_models:
                    return db == 'user_db'
                elif model_label in self.default_models:
                    return db == 'default'
            else:
                # For migrations without specific model
                return True
        return None
