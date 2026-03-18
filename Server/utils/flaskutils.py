from sqlalchemy import or_

def get_filter_params(repoClass, request_args):
    """
    Extracts the filter parameters from request_args in URL, based on the filters defined in the repoClass, which is a subclass of the ReadWriteRepositoryInterface

    Args: repoClass: Some repository class
    request_args: the dict contianing the filter params
    
    Returns: A list of SQL alchemy filter expressions
    """

    ##If we get Back multiple items we would want to join them. So if I had attribute=?,attribute=? same things they are returned as a list. 
    #getlist to return multiple
    filters = []

    filter_dict = repoClass.search_filters

    #Here is where I would need to decide what we are doing with the AND/OR. 

    for key in request_args.keys():
        if key in filter_dict:
            vals = request_args.getlist(key)
            if len(vals) == 1:
                filters.append(filter_dict[key](vals[0]))                
            else: #if len(vals) > 1 #multiple that we need to create an or with
                or_filter = [filter_dict[key](val) for val in vals ]
                filters.append(or_(*or_filter))

    # for key, value in request_args.items():
    #     if key in filter_dict:
    #         filters.append(filter_dict[key](value))
    return filters