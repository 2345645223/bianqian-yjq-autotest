package com.system.mapper;

import com.system.entity.Favorite;
import org.apache.ibatis.annotations.Param;

public interface FavoriteMapper {
    Favorite findByUserIdAndInfoId(@Param("userId") Long userId, 
                                    @Param("infoId") Long infoId);
    
    int insert(Favorite favorite);
    
    int delete(@Param("userId") Long userId, @Param("infoId") Long infoId);
}

